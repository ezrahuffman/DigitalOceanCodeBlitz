import secrets
import string

import psycopg
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app.config import settings
from app.database import get_conn
from app.models import ShortenRequest, ShortenResponse, URLRecord

router = APIRouter()

ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length: int = settings.short_code_length) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


@router.post("/shorten", response_model=ShortenResponse, status_code=201)
async def shorten_url(
    body: ShortenRequest,
    conn: psycopg.AsyncConnection = Depends(get_conn),
):
    original_url = str(body.url)

    # Retry on the unlikely event of a short_code collision
    for _ in range(5):
        short_code = generate_short_code()
        try:
            row = await conn.execute(
                """
                INSERT INTO urls (short_code, original_url)
                VALUES (%s, %s)
                RETURNING short_code, original_url, created_at
                """,
                (short_code, original_url),
            )
            record = await row.fetchone()
            break
        except psycopg.errors.UniqueViolation:
            await conn.rollback()
    else:
        raise HTTPException(status_code=500, detail="Could not generate a unique short code")

    return ShortenResponse(
        short_code=record[0],
        short_url=f"{settings.base_url}/{record[0]}",
        original_url=record[1],
        created_at=record[2],
    )


@router.get("/{short_code}")
async def redirect(
    short_code: str,
    conn: psycopg.AsyncConnection = Depends(get_conn),
):
    row = await conn.execute(
        """
        UPDATE urls
        SET visit_count = visit_count + 1
        WHERE short_code = %s
        RETURNING original_url
        """,
        (short_code,),
    )
    record = await row.fetchone()

    if record is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url=record[0], status_code=301)


@router.get("/api/urls/{short_code}", response_model=URLRecord)
async def get_url_info(
    short_code: str,
    conn: psycopg.AsyncConnection = Depends(get_conn),
):
    row = await conn.execute(
        "SELECT id, short_code, original_url, created_at, visit_count FROM urls WHERE short_code = %s",
        (short_code,),
    )
    record = await row.fetchone()

    if record is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return URLRecord(
        id=record[0],
        short_code=record[1],
        original_url=record[2],
        created_at=record[3],
        visit_count=record[4],
    )
