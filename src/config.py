import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"


def normalise_database_url(url: str) -> str:
    """Ensure SQLAlchemy uses the psycopg2 driver for Postgres URLs."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://") :]
    return url


DATABASE_URL = normalise_database_url(os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL)
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY") or None
JSEARCH_COUNTRY = os.getenv("JSEARCH_COUNTRY") or "in"
JWT_SECRET = os.getenv("JWT_SECRET") or None
_raw_cors = os.getenv("CORS_ORIGINS") or "http://127.0.0.1:3000"
CORS_ORIGINS = [origin.strip() for origin in _raw_cors.split(",") if origin.strip()]
CORS_ORIGIN_REGEX = os.getenv("CORS_ORIGIN_REGEX") or r"^https://.*\.vercel\.app$"
REDIS_URL = os.getenv("REDIS_URL") or None
