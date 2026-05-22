# life-posts-engine

Generate reflective Facebook text posts from a theme pool and schedule them to a page.

## Features

- Theme-based post generation
- OpenAI-generated Facebook copy
- One or two scheduled posts per run
- Configurable timezone and schedule slots
- JSONL run logs

## Requirements

- Python 3.11+
- A Facebook page ID and page access token
- An OpenAI API key

## Install

Windows PowerShell:

```powershell
git clone https://github.com/taskovikj/life-posts-engine.git
cd life-posts-engine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Linux/macOS:

```bash
git clone https://github.com/taskovikj/life-posts-engine.git
cd life-posts-engine
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

- `FB_PAGE_ID`
- `FB_PAGE_TOKEN`
- `OPENAI_API_KEY`
- `SCHEDULE_TIMEZONE`
- `SLOT_1` and `SLOT_2`

## Run

```bash
python scripts/generate_and_schedule_posts.py
```

## Content Files

- `data/themes.txt`: source themes, one per line
- `data/used_themes.txt`: consumed themes
- `logs/schedule.log`: JSONL run log

## License

MIT License.
