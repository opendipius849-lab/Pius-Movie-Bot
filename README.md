# Pius-Movie-Bot

A Python Telegram movie catalogue and stream-delivery bot built with
[Aiogram 3](https://docs.aiogram.dev/) and MongoDB.

## Project layout

```
pius_movie_bot/
├── bot.py            # Entry point: sets up the bot, dispatcher and routers
├── config.py         # Environment-based configuration (loads .env)
├── database.py       # MongoDB (motor) connection and collection helpers
├── keyboards.py      # Inline keyboard builders
├── handlers/
│   ├── user.py       # User-facing commands and movie browsing
│   └── admin.py      # Admin-only movie/link management and stats
├── requirements.txt  # Python dependencies
├── .env.example      # Copy to .env and fill in your credentials
└── .gitignore
```

## Quick start

```bash
cd pius_movie_bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit .env
python bot.py
```

See [`pius_movie_bot/README.md`](pius_movie_bot/README.md) for full features,
the admin workflow, and streaming notes.
