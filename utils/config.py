from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    mongodb_uri: str = "mongodb://localhost:27017"
    db_name: str = "books_crawler"
    api_key: str = "dev-key-change-me"
    crawl_interval: int = 3600
    max_workers: int = 5

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()