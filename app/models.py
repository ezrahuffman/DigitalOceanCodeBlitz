from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime


class URLRecord(BaseModel):
    id: int
    short_code: str
    original_url: str
    created_at: datetime
    visit_count: int
