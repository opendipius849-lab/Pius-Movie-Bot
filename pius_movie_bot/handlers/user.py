import re
from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from keyboards import main_menu, movie_keyboard, list_keyboard, genres_keyboard
from config import PAGE_SIZE, CHANNEL_USERNAME

router = Router()

async def touch_user(user):
    await db.users.update_one(
        {"user_id": user.id},
        {"$set": {"user_id": user.id, "username": user.username, "first_name": user.first_name}},
        upsert=True
    )

async def get_movie(movie_id):
    return await db.movies.find_one({"movie_id": movie_id, "active": True})

def movie_caption(m):
    year = f" ({m['year']})" if m.get("year") else ""
    return (
        f"<b>{m['title']}{year}</b>\n"
        f"⭐ Rating: {m.get('rating') or 'Not set'}\n"
        f"🎭 Genre: {m.get('genre') or 'Unknown'}\n\n"
        f"{m.get('description') or 'No description available.'}"
    )

async def show_movie(target, m, user_id):
    saved = await db.watchlists.find_one({"user_id": user_id, "movie_id": m["movie_id"]}) is not None
    caption = movie_caption(m)
    kb = movie_keyboard(m["movie_id"], saved)
    if m.get("poster_url"):
        try:
            await target.answer_photo(m["poster_url"], caption=caption, reply_markup=kb)
            return
        except Exception:
            pass
    await target.answer(caption, reply_markup=kb)

@router.message(CommandStart())
async def start(message: Message):
    await touch_user(message.from_user)
    await message.answer(
        f"🎬 <b>Welcome to Pius Movies!</b>\n\n"
        f"Search the catalogue, explore movies and save titles to your watchlist.\n"
        f"Use only videos and links that you own or are authorized to distribute.",
        reply_markup=main_menu()
    )

@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "<b>Movie bot commands</b>\n"
        "/start - Main menu\n/search keyword - Search catalogue\n/latest - Latest additions\n"
        "/genres - Browse genres\n/watchlist - Your saved movies\n"
        "/movie ID - Open a movie by its ID\n"
        "Admins: /addmovie (reply to a video), /delmovie ID, /listmovies"
    )

@router.message(Command("menu"))
async def menu_cmd(message: Message):
    await message.answer("🎬 Main menu", reply_markup=main_menu())

@router.message(Command("search"))
async def search_cmd(message: Message):
    query = message.text.partition(" ")[2].strip()
    if not query:
        await message.answer("Use: <code>/search title or keyword</code>")
        return
    await run_search(message, query)

async def run_search(message_or_callback, query):
    regex = re.escape(query)
    cursor = db.movies.find({
        "active": True,
        "$or": [
            {"title": {"$regex": regex, "$options": "i"}},
            {"description": {"$regex": regex, "$options": "i"}},
            {"genre": {"$regex": regex, "$options": "i"}}
        ]
    }).sort("created_at", -1).limit(PAGE_SIZE)
    movies = await cursor.to_list(length=PAGE_SIZE)
    if not movies:
        await message_or_callback.answer("No matching titles found.")
        return
    await message_or_callback.answer(
        f"🔎 Results for <b>{query}</b>:",
        reply_markup=list_keyboard(movies, prefix="latest")
    )

@router.message(Command("latest"))
async def latest_cmd(message: Message):
    await send_latest(message, 0)

async def send_latest(target, page):
    skip = page * PAGE_SIZE
    cursor = db.movies.find({"active": True}).sort("created_at", -1).skip(skip).limit(PAGE_SIZE + 1)
    items = await cursor.to_list(length=PAGE_SIZE + 1)
    has_next = len(items) > PAGE_SIZE
    items = items[:PAGE_SIZE]
    if not items:
        await target.answer("The catalogue is empty for now.")
        return
    await target.answer("🆕 <b>Latest movies</b>", reply_markup=list_keyboard(items, page, has_next, "latest"))

@router.message(Command("genres"))
async def genres_cmd(message: Message):
    await send_genres(message)

async def send_genres(target):
    genres = await db.movies.distinct("genre", {"active": True})
    genres = sorted(g for g in genres if g)
    if not genres:
        await target.answer("No genres have been added yet.")
        return
    await target.answer("🎭 Choose a genre:", reply_markup=genres_keyboard(genres))

@router.message(Command("watchlist"))
async def watchlist_cmd(message: Message):
    await send_watchlist(message, message.from_user.id)

async def send_watchlist(target, user_id):
    saved = await db.watchlists.find({"user_id": user_id}).to_list(length=100)
    ids = [x["movie_id"] for x in saved]
    movies = await db.movies.find({"movie_id": {"$in": ids}, "active": True}).to_list(length=100) if ids else []
    if not movies:
        await target.answer("Your watchlist is empty.")
        return
    await target.answer("❤️ <b>Your watchlist</b>", reply_markup=list_keyboard(movies))

@router.message(Command("movie"))
async def movie_cmd(message: Message):
    movie_id = message.text.partition(" ")[2].strip()
    if not movie_id:
        await message.answer("Use: <code>/movie MOVIE_ID</code>")
        return
    m = await get_movie(movie_id)
    if not m:
        await message.answer("Movie not found.")
        return
    await show_movie(message, m, message.from_user.id)

@router.callback_query(F.data == "menu")
async def menu_cb(call: CallbackQuery):
    await call.message.answer("🎬 Main menu", reply_markup=main_menu())
    await call.answer()

@router.callback_query(F.data == "help")
async def help_cb(call: CallbackQuery):
    await call.message.answer("Use /search, /latest, /genres and /watchlist. Select a title to see details.")
    await call.answer()

@router.callback_query(F.data == "search_prompt")
async def search_prompt(call: CallbackQuery):
    await call.message.answer("Type <code>/search movie title</code> to search.")
    await call.answer()

@router.callback_query(F.data == "genres")
async def genres_cb(call: CallbackQuery):
    await send_genres(call.message)
    await call.answer()

@router.callback_query(F.data == "watchlist")
async def watchlist_cb(call: CallbackQuery):
    await send_watchlist(call.message, call.from_user.id)
    await call.answer()

@router.callback_query(F.data.startswith("latest:"))
async def latest_page(call: CallbackQuery):
    page = int(call.data.split(":")[1])
    await send_latest(call.message, page)
    await call.answer()

@router.callback_query(F.data.startswith("genre:"))
async def genre_cb(call: CallbackQuery):
    genre = call.data.split(":", 1)[1]
    movies = await db.movies.find({"active": True, "genre": genre}).sort("created_at", -1).limit(PAGE_SIZE).to_list(length=PAGE_SIZE)
    if movies:
        await call.message.answer(f"🎭 <b>{genre}</b>", reply_markup=list_keyboard(movies))
    else:
        await call.message.answer("No movies in this genre yet.")
    await call.answer()

@router.callback_query(F.data.startswith("movie:"))
async def movie_cb(call: CallbackQuery):
    movie_id = call.data.split(":", 1)[1]
    m = await get_movie(movie_id)
    if m:
        await show_movie(call.message, m, call.from_user.id)
    else:
        await call.message.answer("Movie not found.")
    await call.answer()

@router.callback_query(F.data.startswith("save:"))
async def save_cb(call: CallbackQuery):
    movie_id = call.data.split(":", 1)[1]
    m = await get_movie(movie_id)
    if not m:
        await call.answer("Movie not found.", show_alert=True)
        return
    key = {"user_id": call.from_user.id, "movie_id": movie_id}
    existing = await db.watchlists.find_one(key)
    if existing:
        await db.watchlists.delete_one(key)
        await call.answer("Removed from watchlist.")
    else:
        await db.watchlists.insert_one(key)
        await call.answer("Added to watchlist.")

@router.callback_query(F.data.startswith("watch:"))
async def watch_cb(call: CallbackQuery):
    movie_id = call.data.split(":", 1)[1]
    m = await get_movie(movie_id)
    if not m:
        await call.answer("Movie not found.", show_alert=True)
        return
    file_id = m.get("telegram_file_id")
    if file_id:
        await call.message.answer_video(file_id, caption=f"▶️ <b>{m['title']}</b>")
        await db.movies.update_one({"movie_id": movie_id}, {"$inc": {"views": 1}})
    elif m.get("stream_url"):
        await call.message.answer(
            f"▶️ <b>{m['title']}</b>\n\n<a href=\"{m['stream_url']}\">Open authorized stream</a>",
            disable_web_page_preview=True
        )
        await db.movies.update_one({"movie_id": movie_id}, {"$inc": {"views": 1}})
    else:
        await call.message.answer("A licensed video source has not been added for this title yet.")
    await call.answer()

