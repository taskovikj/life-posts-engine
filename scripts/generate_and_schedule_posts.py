import json
import os
import random
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / '.env', override=False)

FB_PAGE_ID = os.getenv('FB_PAGE_ID', '').strip()
FB_PAGE_TOKEN = os.getenv('FB_PAGE_TOKEN', '').strip().strip('"')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '').strip()
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini').strip()

SCHEDULE_TZ = os.getenv('SCHEDULE_TIMEZONE', 'America/New_York').strip()
SLOT_1 = os.getenv('SLOT_1', '09:30').strip()
SLOT_2 = os.getenv('SLOT_2', '19:30').strip()
SCHEDULE_DAY_OFFSET = int(os.getenv('SCHEDULE_DAY_OFFSET', '1'))
POST_COUNT = int(os.getenv('POST_COUNT', '2'))

THEMES_FILE = BASE / 'data' / 'themes.txt'
USED_FILE = BASE / 'data' / 'used_themes.txt'
LOG_FILE = BASE / 'logs' / 'schedule.log'


def read_lines(path: Path):
    if not path.exists():
        return []
    return [ln.strip() for ln in path.read_text(encoding='utf-8', errors='ignore').splitlines() if ln.strip()]


def append_line(path: Path, line: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def pick_themes(n: int):
    themes = read_lines(THEMES_FILE)
    used = set(read_lines(USED_FILE))
    available = [t for t in themes if t not in used]

    if len(available) < n:
        raise SystemExit(f'Not enough unused themes. Need {n}, available {len(available)}. Add more to {THEMES_FILE}')

    return random.sample(available, n)


def generate_post(theme: str):
    if not OPENAI_API_KEY:
        raise SystemExit('Missing OPENAI_API_KEY in .env')

    prompt = (
        'Write a highly engaging Facebook post for older US adults (45+) in a reflective life-wisdom style.\n'
        f'Theme: {theme}\n\n'
        'Style rules:\n'
        '- Start with a strong emotional hook in the first 1 to 2 lines.\n'
        '- 12 to 18 short lines total.\n'
        '- Put one empty line between each line (double newline).\n'
        '- Use simple, clear language that feels personal and relatable.\n'
        '- Calm but powerful tone, emotionally resonant, practical life truth.\n'
        '- No emojis.\n'
        '- No hashtags.\n'
        '- End with a strong CTA in exactly 3 lines:\n'
        '  1) A line like: Like if this is true for you.\n'
        '  2) Ask to follow the page for daily wisdom.\n'
        '  3) Ask to comment one specific phrase directly relevant to the post theme, in quotes.\n'
        '     Example: Comment "I choose peace" or Comment "I am stronger now".\n'
        '- Return only the post text.\n'
    )

    r = requests.post(
        'https://api.openai.com/v1/chat/completions',
        headers={
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'Content-Type': 'application/json',
        },
        json={
            'model': OPENAI_MODEL,
            'temperature': 0.85,
            'messages': [
                {
                    'role': 'system',
                    'content': 'You write highly engaging life-reflection posts for 40+ audiences. Output clean plain text only.'
                },
                {'role': 'user', 'content': prompt},
            ],
        },
        timeout=90,
    )

    if r.status_code >= 400:
        raise SystemExit(f'OpenAI error {r.status_code}: {r.text}')

    return r.json()['choices'][0]['message']['content'].strip()


def schedule_times():
    tz = ZoneInfo(SCHEDULE_TZ)
    base_day = datetime.now(tz).date() + timedelta(days=SCHEDULE_DAY_OFFSET)

    def parse_hm(hm: str):
        h, m = hm.split(':')
        return int(h), int(m)

    h1, m1 = parse_hm(SLOT_1)
    h2, m2 = parse_hm(SLOT_2)

    t1 = datetime(base_day.year, base_day.month, base_day.day, h1, m1, tzinfo=tz)
    t2 = datetime(base_day.year, base_day.month, base_day.day, h2, m2, tzinfo=tz)
    return [t1, t2]


def schedule_fb_text(message: str, when_dt: datetime):
    if not FB_PAGE_ID or not FB_PAGE_TOKEN:
        raise SystemExit('Missing FB_PAGE_ID or FB_PAGE_TOKEN in .env')

    url = f'https://graph.facebook.com/v23.0/{FB_PAGE_ID}/feed'
    epoch = int(when_dt.timestamp())

    r = requests.post(
        url,
        data={
            'message': message,
            'published': 'false',
            'scheduled_publish_time': str(epoch),
            'access_token': FB_PAGE_TOKEN,
        },
        timeout=60,
    )

    if r.status_code >= 400:
        raise RuntimeError(f'FB schedule failed ({r.status_code}): {r.text}')

    data = r.json()
    return data.get('id', ''), epoch


def log_line(payload: dict):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open('a', encoding='utf-8') as f:
        f.write(json.dumps(payload, ensure_ascii=False) + '\n')


def main():
    count = max(1, min(POST_COUNT, 2))
    themes = pick_themes(count)
    slots = schedule_times()[:count]

    for theme, when_dt in zip(themes, slots):
        post = generate_post(theme)
        post_id, epoch = schedule_fb_text(post, when_dt)

        append_line(USED_FILE, theme)
        log_line(
            {
                'created_at_utc': datetime.utcnow().isoformat() + 'Z',
                'theme': theme,
                'scheduled_local': when_dt.isoformat(),
                'scheduled_epoch': epoch,
                'post_id': post_id,
                'preview': post[:140],
            }
        )

        print(f'OK theme={theme!r} -> post_id={post_id} at {when_dt.isoformat()}')


if __name__ == '__main__':
    main()
