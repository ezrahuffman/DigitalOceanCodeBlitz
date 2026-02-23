import os

# Must be set before any app module is imported so that pydantic_settings can
# read it when constructing the Settings singleton.
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/testdb")

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from main import app
from app.database import get_conn


@pytest.fixture
def mock_conn():
    """A mock psycopg async connection."""
    return AsyncMock()


@pytest.fixture
async def client(mock_conn):
    """
    HTTP test client wired to the FastAPI app with the DB dependency replaced
    by a mock connection and the lifespan pool initialisation patched out.
    """

    async def _override_get_conn():
        yield mock_conn

    app.dependency_overrides[get_conn] = _override_get_conn

    # Patch the names as they appear in main.py (where they were imported to)
    with (
        patch("main.init_pool", new_callable=AsyncMock),
        patch("main.close_pool", new_callable=AsyncMock),
    ):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as c:
            yield c

    app.dependency_overrides.clear()
