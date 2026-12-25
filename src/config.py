import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"

DATABASE_URL = os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY") or None
JSEARCH_COUNTRY = os.getenv("JSEARCH_COUNTRY") or "in"
