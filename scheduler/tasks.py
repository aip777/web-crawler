from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from crawler.scraper import BookScraper
from crawler.service import BookService
from utils.config import get_settings

cfg = get_settings()
sched = AsyncIOScheduler()


async def run_crawl():
    print("Crawl started...")

    async with BookScraper() as scraper:
        data = await scraper.crawl()

        counts = {"created": 0, "updated": 0, "no_change": 0, "errors": 0}

        for book in data:
            try:
                res = await BookService.save(book)
                counts[res['status']] += 1
            except Exception as e:
                counts['errors'] += 1
                print(f"Save error: {e}")

        print(f"Done: {counts}")
        return counts


def start():
    trigger = IntervalTrigger(seconds=cfg.crawl_interval)
    sched.add_job(run_crawl, trigger, id='crawler')
    sched.start()
    print(f"Scheduler running (interval: {cfg.crawl_interval}s)")


def stop():
    sched.shutdown()