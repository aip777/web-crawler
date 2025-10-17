import httpx
import asyncio
from bs4 import BeautifulSoup
from typing import List
from utils.hashing import hash_content
import random


class BookScraper:

    def __init__(self):
        self.base = "https://books.toscrape.com"
        self.client = None
        self.retries = 3

    async def __aenter__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        return self

    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()

    async def get(self, url, attempt=0):
        try:
            await asyncio.sleep(random.uniform(0.3, 1.0))
            r = await self.client.get(url)
            r.raise_for_status()
            return r.text
        except Exception as e:
            if attempt < self.retries:
                wait = (2 ** attempt) + random.random()
                await asyncio.sleep(wait)
                return await self.get(url, attempt + 1)
            raise e

    def rating_num(self, classes):
        mapping = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        for c in classes:
            if c in mapping:
                return mapping[c]
        return 0

    async def categories(self):
        html = await self.get(self.base)
        soup = BeautifulSoup(html, 'lxml')

        results = []
        nav = soup.find('ul', class_='nav-list')
        if nav:
            for link in nav.find_all('a')[1:]:
                results.append({
                    'name': link.text.strip(),
                    'url': f"{self.base}/{link.get('href')}"
                })
        return results

    async def book_detail(self, url):
        html = await self.get(url)
        soup = BeautifulSoup(html, 'lxml')

        info = {'url': url}

        main = soup.find('div', class_='product_main')
        if main:
            h = main.find('h1')
            info['title'] = h.text if h else ''

            p = main.find('p', class_='price_color')
            if p:
                price_str = p.text.replace('£', '').replace('Â', '')
                info['price'] = float(price_str) if price_str else 0.0

            avail = main.find('p', class_='instock availability')
            info['availability'] = avail.text.strip() if avail else 'Unknown'

            stars = main.find('p', class_='star-rating')
            info['rating'] = self.rating_num(stars.get('class', [])) if stars else 0

        tbl = soup.find('table', class_='table-striped')
        if tbl:
            for row in tbl.find_all('tr'):
                th = row.find('th')
                if th and th.text == 'UPC':
                    info['upc'] = row.find('td').text

        desc = soup.find('div', id='product_description')
        if desc:
            p = desc.find_next_sibling('p')
            info['description'] = p.text if p else None

        img_div = soup.find('div', class_='item active')
        if img_div:
            img = img_div.find('img')
            if img:
                src = img.get('src', '')
                info['image_url'] = f"{self.base}/{src.replace('../', '')}"

        content = f"{info.get('title','')}{info.get('price','')}{info.get('availability','')}"
        info['content_hash'] = hash_content(content)

        return info

    async def category_books(self, cat_url):
        urls = []
        page = 1

        while True:
            url = cat_url if page == 1 else cat_url.replace('index.html', f'page-{page}.html')

            try:
                html = await self.get(url)
            except:
                break

            soup = BeautifulSoup(html, 'lxml')
            items = soup.find_all('article', class_='product_pod')

            if not items:
                break

            for item in items:
                h3 = item.find('h3')
                if h3:
                    a = h3.find('a')
                    if a:
                        href = a.get('href', '')
                        full = f"{self.base}/catalogue/{href.replace('../../../', '')}"
                        urls.append(full)

            page += 1

        return urls

    async def crawl(self):
        books = []
        cats = await self.categories()

        for cat in cats:
            book_urls = await self.category_books(cat['url'])

            for url in book_urls:
                try:
                    data = await self.book_detail(url)
                    data['category'] = cat['name']
                    books.append(data)
                except Exception as e:
                    print(f"Failed: {url} - {e}")

        return books