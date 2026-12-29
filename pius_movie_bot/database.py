from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGODB_URI, DATABASE_NAME

class Database:
    def __init__(self):
        self.client = None
        self.db = None

    async def connect(self):
        self.client = AsyncIOMotorClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
        await self.client.admin.command("ping")
        self.db = self.client[DATABASE_NAME]
        await self.db.movies.create_index([("title", "text"), ("description", "text"), ("genre", 1)])
        await self.db.movies.create_index("movie_id", unique=True)
        await self.db.users.create_index("user_id", unique=True)
        await self.db.watchlists.create_index([("user_id", 1), ("movie_id", 1)], unique=True)

    async def close(self):
        if self.client:
            self.client.close()

    @property
    def movies(self):
        return self.db.movies

    @property
    def users(self):
        return self.db.users

    @property
    def watchlists(self):
        return self.db.watchlists

db = Database()
