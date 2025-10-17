from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Book(BaseModel):
    url: str
    title: str
    price: float
    rating: int
    availability: str
    category: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    upc: Optional[str] = None
    content_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class BookChange(BaseModel):
    book_url: str
    field: str
    old_value: str
    new_value: str
    detected_at: datetime = Field(default_factory=datetime.utcnow)