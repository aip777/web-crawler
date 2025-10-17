from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from utils.config import get_settings

cfg = get_settings()


class DB:
    client: Optional[AsyncIOMotorClient] = None

    @classmethod
    async def connect(cls):
        cls.client = AsyncIOMotorClient(cfg.mongodb_uri)

    @classmethod
    async def close(cls):
        if cls.client:
            cls.client.close()

    @classmethod
    def get_db(cls):
        return cls.client[cfg.db_name]


async def books_col():
    return DB.get_db().books


async def changes_col():
    return DB.get_db().changes