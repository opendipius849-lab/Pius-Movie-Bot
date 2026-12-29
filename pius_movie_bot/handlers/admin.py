import re
import uuid
from datetime import datetime, timezone
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from config import ADMIN_IDS
from database import db

router = Router()

def is_admin(message: Message):
    return message.from_user and message.from_user.id in ADMIN_IDS

@router.message(Command("admin"))
async def admin_cmd(message: Message):
    if not is_admin(message):
        return
    await message.answer(
        "<b>Admin commands</b>\n"
        "/addmovie TITLE | YEAR | GENRE | DESCRIPTION (reply to an authorized video)\n"
        "/addlink TITLE | YEAR | GENRE | URL | DESCRIPTION\n"
        "/delmovie MOVIE_ID\n/listmovies\n"
        "Send a video with caption: <code>/quickadd TITLE | YEAR | GENRE | DESCRIPTION</code>"
    )

@router.message(Command("addmovie"))
async def add_movie(message: Message):
    if not is_admin(message):
        return
    if not message.reply_to_message or not message.reply_to_message.video:
        await message.answer("Reply to an authorized Telegram video with:\n<code>/addmovie TITLE | YEAR | GENRE | DESCRIPTION</code>")
        return
    raw = message.text.partition(" ")[2]
    parts = [p.strip() for p in raw.split("|", 3)]
    if len(parts) < 3 or not parts[0]:
        await message.answer("Format: <code>/addmovie TITLE | YEAR | GENRE | DESCRIPTION</code>")
        return
    title, year, genre = parts[:3]
    description = parts[3] if len(parts) > 3 else ""
    video = message.reply_to_message.video
    movie_id = uuid.uuid4().hex[:8]
    doc = {
        "movie_id": movie_id, "title": title, "year": year, "genre": genre,
        "description": description, "telegram_file_id": video.file_id,
        "active": True, "views": 0, "created_at": datetime.now(timezone.utc)
    }
    await db.movies.insert_one(doc)
    await message.answer(f"✅ Added <b>{title}</b>\nMovie ID: <code>{movie_id}</code>")

@router.message(Command("addlink"))
async def add_link(message: Message):
    if not is_admin(message):
        return
    raw = message.text.partition(" ")[2]
    parts = [p.strip() for p in raw.split("|", 4)]
    if len(parts) < 4:
        await message.answer("Format: <code>/addlink TITLE | YEAR | GENRE | URL | DESCRIPTION</code>")
        return
    title, year, genre, url = parts[:4]
    description = parts[4] if len(parts) > 4 else ""
    if not re.match(r"^https://", url, re.I):
        await message.answer("Please use a secure https:// URL for an authorized stream.")
        return
    movie_id = uuid.uuid4().hex[:8]
    await db.movies.insert_one({
        "movie_id": movie_id, "title": title, "year": year, "genre": genre,
        "description": description, "stream_url": url, "active": True,
        "views": 0, "created_at": datetime.now(timezone.utc)
    })
    await message.answer(f"✅ Added <b>{title}</b>\nMovie ID: <code>{movie_id}</code>")

@router.message(Command("quickadd"))
async def quick_add(message: Message):
    if not is_admin(message):
        return
    if not message.video:
        await message.answer("Send an authorized video with caption:\n<code>/quickadd TITLE | YEAR | GENRE | DESCRIPTION</code>")
        return
    raw = message.caption.partition(" ")[2] if message.caption else ""
    parts = [p.strip() for p in raw.split("|", 3)]
    if len(parts) < 3:
        await message.answer("Format: <code>/quickadd TITLE | YEAR | GENRE | DESCRIPTION</code>")
        return
    title, year, genre = parts[:3]
    description = parts[3] if len(parts) > 3 else ""
    movie_id = uuid.uuid4().hex[:8]
    await db.movies.insert_one({
        "movie_id": movie_id, "title": title, "year": year, "genre": genre,
        "description": description, "telegram_file_id": message.video.file_id,
        "active": True, "views": 0, "created_at": datetime.now(timezone.utc)
    })
    await message.answer(f"✅ Added {title}. ID: <code>{movie_id}</code>")

@router.message(Command("delmovie"))
async def delete_movie(message: Message):
    if not is_admin(message):
        return
    movie_id = message.text.partition(" ")[2].strip()
    if not movie_id:
        await message.answer("Use: <code>/delmovie MOVIE_ID</code>")
        return
    result = await db.movies.update_one({"movie_id": movie_id}, {"$set": {"active": False}})
    await message.answer("🗑️ Movie disabled." if result.modified_count else "Movie ID not found.")

@router.message(Command("listmovies"))
async def list_movies(message: Message):
    if not is_admin(message):
        return
    items = await db.movies.find({"active": True}).sort("created_at", -1).limit(50).to_list(length=50)
    if not items:
        await message.answer("No movies in catalogue.")
        return
    lines = [f"• <b>{m['title']}</b> — <code>{m['movie_id']}</code>" for m in items]
    await message.answer("<b>Catalogue</b>\n" + "\n".join(lines))

@router.message(Command("stats"))
async def stats(message: Message):
    if not is_admin(message):
        return
    movies = await db.movies.count_documents({"active": True})
    users = await db.users.count_documents({})
    views = await db.movies.aggregate([{"$group": {"_id": None, "total": {"$sum": "$views"}}}]).to_list(length=1)
    total_views = views[0]["total"] if views else 0
    await message.answer(f"📊 Movies: {movies}\n👥 Users: {users}\n▶️ Views: {total_views}")
