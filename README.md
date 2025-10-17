# Books Crawler

Async web scraper for books.toscrape.com with MongoDB storage, change detection, and REST API.

## Setup

```bash
pip install -r requirements.txt
```

Configure `.env`:
```env
MONGODB_URI=mongodb://localhost:27017
DB_NAME=books_crawler
API_KEY=your-secret-key
CRAWL_INTERVAL=3600
MAX_WORKERS=5
```

## Running

Start MongoDB:
```bash
docker run -d -p 27017:27017 mongo
```

Start the API:
```bash
python -m api.app
```

Server runs at: **http://localhost:8000**

## API Endpoints

All requests require `X-API-Key` header.

### Get Books
```bash
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/api/books?skip=0&limit=100"
```

### Find Book by URL
```bash
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/api/books/url?url=https://books.toscrape.com/..."
```

### Get Changes
```bash
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/api/changes?skip=0&limit=50"
```

### Trigger Manual Crawl
```bash
curl -X POST -H "X-API-Key: your-key" \
  http://localhost:8000/api/crawl
```

### Health Check
```bash
curl http://localhost:8000/api/health
```

## How It Works

### Scraper
- Uses httpx for async HTTP requests
- BeautifulSoup + lxml for parsing
- Retry logic with exponential backoff (max 3 attempts)
- Random delays (0.3-1.0s) for rate limiting
- Scrapes all categories and paginated results

### Change Detection
- Generates SHA256 hash from title + price + availability
- Compares hash on each crawl
- Logs changes to `changes` collection
- Tracks which fields changed (price/availability)

### Scheduler
- APScheduler runs crawl job automatically
- Default interval: 1 hour (3600s)
- Configurable via `CRAWL_INTERVAL` env var

### Database
**Collections:**
- `books` - Book data with hashes
- `changes` - Change history

## Testing

```bash
pytest
pytest -v
```

## Project Structure

```
api/          FastAPI app and routes
crawler/      Scraping logic and DB
scheduler/    Background jobs
utils/        Config and helpers
tests/        Unit tests
```

## Tech Stack

- **FastAPI** - REST API
- **Motor** - Async MongoDB driver
- **httpx** - Async HTTP client
- **BeautifulSoup4** - HTML parsing
- **APScheduler** - Task scheduling
- **Pydantic** - Data validation
- **pytest** - Testing

## Notes

- Scheduler starts automatically on app startup
- Change detection uses content hashing for efficiency
- All endpoints return JSON
- MongoDB connection managed via lifespan events