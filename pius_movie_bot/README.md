# Pius Movies Telegram Bot

A Python Telegram movie catalogue/stream-delivery bot using Aiogram 3 and MongoDB.

## Features
- `/start`, `/help`, `/menu`
- Search, latest titles, genre browsing and movie details
- Watchlist stored per Telegram user
- Deliver videos stored in Telegram using `file_id`
- Open secure HTTPS streaming links that you are authorized to distribute
- Admin-only movie upload, link registration, deletion and stats

## Requirements
- Python 3.10+
- A Telegram bot token from `@BotFather`
- MongoDB Atlas or another reachable MongoDB server

## Install
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` and set `BOT_TOKEN`, `MONGODB_URI`, and your numeric Telegram user ID in `ADMIN_IDS`.

Get your Telegram numeric ID using a trusted ID bot, or inspect the `from_user.id` field in your own bot logs. Never publish your bot token or MongoDB password.

## Run
```bash
python bot.py
```

## Admin workflow
1. Add your Telegram numeric user ID to `ADMIN_IDS`.
2. Restart the bot.
3. Send an authorized video to the bot, or send it to a private admin chat with the bot.
4. Reply to that video with:
   `/addmovie Title | 2025 | Action | Short description`
5. The bot replies with a generated movie ID.
6. Users can search for the title and tap **Watch**.

For a secure external stream:
`/addlink Title | 2025 | Drama | https://your-authorized-host.example/movie.m3u8 | Description`

The link must be HTTPS. The bot displays it as a link; it does not proxy, transcode, or guarantee playback of HLS/MP4 URLs.

## Important streaming notes
- Only upload or link videos you own, have licensed, or are otherwise authorized to distribute.
- Telegram file delivery is subject to Telegram's current Bot API file-size and media rules. The bot reuses Telegram `file_id` values; it does not bypass those limits.
- For large libraries, use a licensed video host/CDN and store its authorized HTTPS playback URL.
- Do not put real secrets in GitHub. Keep `.env` private.
- This starter uses long polling, so run one bot process only.

## MongoDB collections
- `movies`: title, year, genre, description, Telegram file ID or authorized stream URL, active state and view count.
- `users`: Telegram user profile basics.
- `watchlists`: user/movie pairs.
