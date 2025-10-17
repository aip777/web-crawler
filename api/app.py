from fastapi import FastAPI
from contextlib import asynccontextmanager
from crawler.database import DB
from scheduler.tasks import start, stop
from .endpoints import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await DB.connect()
    start()
    yield
    stop()
    await DB.close()


app = FastAPI(title="Books Crawler", lifespan=lifespan)
app.include_router(router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)