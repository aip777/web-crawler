from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader
from utils.config import get_settings

cfg = get_settings()
key_header = APIKeyHeader(name="X-API-Key")


async def check_key(key: str = Security(key_header)):
    if key != cfg.api_key:
        raise HTTPException(status_code=403, detail="Invalid key")
    return key