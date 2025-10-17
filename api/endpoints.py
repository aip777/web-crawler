from fastapi import APIRouter, Depends, HTTPException
from crawler.service import BookService
from .auth import check_key
import asyncio

router = APIRouter()


@router.get("/books")
async def get_books(skip: int = 0, limit: int = 100, key: str = Depends(check_key)):
    results = await BookService.list_books(skip, limit)
    for r in results:
        r['_id'] = str(r['_id'])
    return {"books": results, "total": len(results)}


@router.get("/books/url")
async def find_book(url: str, key: str = Depends(check_key)):
    book = await BookService.find_by_url(url)
    if not book:
        raise HTTPException(404, "Not found")
    book['_id'] = str(book['_id'])
    return book


@router.get("/changes")
async def get_changes(skip: int = 0, limit: int = 50, key: str = Depends(check_key)):
    results = await BookService.list_changes(skip, limit)
    for r in results:
        r['_id'] = str(r['_id'])
    return {"changes": results, "total": len(results)}


@router.post("/crawl")
async def start_crawl(key: str = Depends(check_key)):
    from scheduler.tasks import run_crawl
    asyncio.create_task(run_crawl())
    return {"status": "started"}


@router.get("/health")
async def health():
    return {"status": "ok"}