import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"

DATABASE_URL = os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID") or None
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY") or None
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY") or "in"
