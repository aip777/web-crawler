from .database import books_col, changes_col
from utils.hashing import has_changed
from datetime import datetime


class BookService:

    @staticmethod
    async def save(data):
        col = await books_col()
        existing = await col.find_one({"url": data['url']})

        if existing:
            changes = []

            if has_changed(existing.get('content_hash'), data.get('content_hash')):
                for field in ['price', 'availability']:
                    old = str(existing.get(field, ''))
                    new = str(data.get(field, ''))
                    if old != new:
                        changes.append({
                            'book_url': data['url'],
                            'field': field,
                            'old_value': old,
                            'new_value': new,
                            'detected_at': datetime.utcnow()
                        })

                if changes:
                    ch_col = await changes_col()
                    await ch_col.insert_many(changes)

                data['updated_at'] = datetime.utcnow()
                data['created_at'] = existing['created_at']
                await col.replace_one({"url": data['url']}, data)
                return {"status": "updated", "changes": len(changes)}

            return {"status": "no_change"}

        data['created_at'] = datetime.utcnow()
        data['updated_at'] = datetime.utcnow()
        await col.insert_one(data)
        return {"status": "created"}

    @staticmethod
    async def list_books(skip=0, limit=100):
        col = await books_col()
        cursor = col.find().skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    @staticmethod
    async def find_by_url(url):
        col = await books_col()
        return await col.find_one({"url": url})

    @staticmethod
    async def list_changes(skip=0, limit=50):
        col = await changes_col()
        cursor = col.find().sort('detected_at', -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)