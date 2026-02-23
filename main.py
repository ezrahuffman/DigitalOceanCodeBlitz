from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.database import close_pool, init_db, init_pool
from app.routes.urls import router as urls_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_pool()
    await init_db()
    yield
    await close_pool()


app = FastAPI(
    title="URL Shortener",
    description="A simple URL shortening service",
    version="0.1.0",
    lifespan=lifespan,
)

@app.get("/health")
async def health_check():
    return {"status": "ok"}


app.include_router(urls_router)
