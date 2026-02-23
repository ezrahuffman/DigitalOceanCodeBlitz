"""
Automated tests for the URL-shortener API.

Run with:
    pytest

All tests use a mock database connection so no real PostgreSQL instance is
required.
"""

import string
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest

from app.routes.urls import generate_short_code


# ── Unit tests: generate_short_code ──────────────────────────────────────────

class TestGenerateShortCode:
    def test_default_length(self):
        assert len(generate_short_code()) == 7

    def test_custom_length(self):
        assert len(generate_short_code(length=12)) == 12

    def test_only_valid_characters(self):
        valid = set(string.ascii_letters + string.digits)
        for _ in range(50):
            assert all(c in valid for c in generate_short_code())

    def test_codes_are_random(self):
        # 100 draws from a 62^7 space: collision probability is negligible
        codes = {generate_short_code() for _ in range(100)}
        assert len(codes) >= 95


# ── Health check ──────────────────────────────────────────────────────────────

async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ── POST /shorten ─────────────────────────────────────────────────────────────

async def test_shorten_url_returns_201(client, mock_conn):
    created_at = datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
    cursor = AsyncMock()
    cursor.fetchone.return_value = ("abc1234", "https://example.com/", created_at)
    mock_conn.execute.return_value = cursor

    response = await client.post("/shorten", json={"url": "https://example.com/"})

    assert response.status_code == 201
    data = response.json()
    assert data["short_code"] == "abc1234"
    assert data["original_url"] == "https://example.com/"
    assert data["short_url"].endswith("/abc1234")


async def test_shorten_url_rejects_invalid_url(client):
    response = await client.post("/shorten", json={"url": "not-a-url"})
    assert response.status_code == 422


async def test_shorten_url_rejects_missing_body(client):
    response = await client.post("/shorten", json={})
    assert response.status_code == 422


async def test_shorten_url_collision_retry_exhausted(client, mock_conn):
    """If every insert raises UniqueViolation the endpoint returns 500."""
    import psycopg

    mock_conn.execute.side_effect = psycopg.errors.UniqueViolation
    mock_conn.rollback = AsyncMock()

    response = await client.post("/shorten", json={"url": "https://example.com/"})
    assert response.status_code == 500


# ── GET /{short_code} ─────────────────────────────────────────────────────────

async def test_redirect_returns_301(client, mock_conn):
    cursor = AsyncMock()
    cursor.fetchone.return_value = ("https://example.com/",)
    mock_conn.execute.return_value = cursor

    response = await client.get("/abc1234", follow_redirects=False)

    assert response.status_code == 301
    assert response.headers["location"] == "https://example.com/"


async def test_redirect_increments_visit_count(client, mock_conn):
    """The UPDATE … RETURNING query should be called with the short code."""
    cursor = AsyncMock()
    cursor.fetchone.return_value = ("https://example.com/",)
    mock_conn.execute.return_value = cursor

    await client.get("/abc1234", follow_redirects=False)

    call_args = mock_conn.execute.call_args
    assert "visit_count" in call_args[0][0]
    assert "abc1234" in call_args[0][1]


async def test_redirect_not_found_returns_404(client, mock_conn):
    cursor = AsyncMock()
    cursor.fetchone.return_value = None
    mock_conn.execute.return_value = cursor

    response = await client.get("/doesnotexist")
    assert response.status_code == 404


# ── GET /api/urls/{short_code} ────────────────────────────────────────────────

async def test_get_url_info_returns_record(client, mock_conn):
    created_at = datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
    cursor = AsyncMock()
    cursor.fetchone.return_value = (42, "abc1234", "https://example.com/", created_at, 7)
    mock_conn.execute.return_value = cursor

    response = await client.get("/api/urls/abc1234")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 42
    assert data["short_code"] == "abc1234"
    assert data["original_url"] == "https://example.com/"
    assert data["visit_count"] == 7


async def test_get_url_info_not_found_returns_404(client, mock_conn):
    cursor = AsyncMock()
    cursor.fetchone.return_value = None
    mock_conn.execute.return_value = cursor

    response = await client.get("/api/urls/doesnotexist")
    assert response.status_code == 404
