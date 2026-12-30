from collections.abc import Generator
from contextlib import contextmanager
from functools import lru_cache
from typing import Any

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.engine import Connection

from src.config import DATABASE_URL as CONFIG_DATABASE_URL


def normalise_database_url(url: str) -> str:
    """Ensure SQLAlchemy uses the psycopg2 driver for Postgres URLs."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://") :]
    return url


@lru_cache(maxsize=1)
def _get_engine() -> Any:
    return create_engine(
        normalise_database_url(CONFIG_DATABASE_URL),
        pool_pre_ping=True,
    )


def get_db() -> Generator[Connection, None, None]:
    """Yield a database connection per request (overridden in unit tests)."""
    engine = _get_engine()
    with engine.connect() as conn:
        yield conn


@contextmanager
def open_db(request: Request) -> Generator[Connection, None, None]:
    """Lazily open a DB connection only when needed (respects FastAPI overrides)."""
    provider = request.app.dependency_overrides.get(get_db, get_db)
    gen = provider()
    conn = next(gen)
    try:
        yield conn
    finally:
        try:
            next(gen)
        except StopIteration:
            pass
