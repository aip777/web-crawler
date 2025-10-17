import pytest
from crawler.scraper import BookScraper


@pytest.mark.asyncio
async def test_rating():
    s = BookScraper()
    assert s.rating_num(['Three']) == 3
    assert s.rating_num(['Five']) == 5
    assert s.rating_num([]) == 0


@pytest.mark.asyncio
async def test_context():
    async with BookScraper() as s:
        assert s.client is not None
        assert s.base == "https://books.toscrape.com"