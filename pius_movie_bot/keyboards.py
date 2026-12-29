from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import PAGE_SIZE

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔎 Search movies", callback_data="search_prompt"),
         InlineKeyboardButton(text="🔥 Latest movies", callback_data="latest:0")],
        [InlineKeyboardButton(text="🎭 Genres", callback_data="genres"),
         InlineKeyboardButton(text="❤️ My watchlist", callback_data="watchlist")],
        [InlineKeyboardButton(text="ℹ️ Help", callback_data="help")]
    ])

def movie_keyboard(movie_id, saved=False):
    save_text = "❌ Remove from watchlist" if saved else "❤️ Add to watchlist"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Watch", callback_data=f"watch:{movie_id}")],
        [InlineKeyboardButton(text=save_text, callback_data=f"save:{movie_id}")],
        [InlineKeyboardButton(text="⬅️ Main menu", callback_data="menu")]
    ])

def list_keyboard(movies, page=0, has_next=False, prefix="list"):
    rows = []
    for m in movies:
        rows.append([InlineKeyboardButton(
            text=f"🎬 {m['title']}"[:60],
            callback_data=f"movie:{m['movie_id']}"
        )])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ Previous", callback_data=f"{prefix}:{page-1}"))
    if has_next:
        nav.append(InlineKeyboardButton(text="Next ➡️", callback_data=f"{prefix}:{page+1}"))
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="🏠 Menu", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def genres_keyboard(genres):
    rows = [[InlineKeyboardButton(text=g, callback_data=f"genre:{g}")] for g in genres[:30]]
    rows.append([InlineKeyboardButton(text="🏠 Menu", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
