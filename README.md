# life-posts-engine

Generate reflective Facebook text posts from themes and schedule them.

## Features
- Theme-pool based post generation
- OpenAI-generated copy in a consistent style
- 1-2 scheduled posts per run
- Simple JSONL run logs

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Required environment variables
- `FB_PAGE_ID`
- `FB_PAGE_TOKEN`
- `OPENAI_API_KEY`

## Run
```bash
python3 scripts/generate_and_schedule_posts.py
```

## Configuration notes
Set in `.env`:
- scheduling timezone and slots (`SLOT_1`, `SLOT_2`)
- day offset (`SCHEDULE_DAY_OFFSET`)
- OpenAI model
- post count (`POST_COUNT`, capped at 2)

## Content files
- `data/themes.txt`: source themes
- `data/used_themes.txt`: consumed themes

## Safety
Keep all credentials in environment variables. Never commit real secrets.
