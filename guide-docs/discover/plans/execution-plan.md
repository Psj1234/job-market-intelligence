# Execution Plan — Phase 0 (Setup)

This plan keeps Phase 0 to two small units of work so every requirement is built in order and tested with real output.

## Unit 1: Project skeleton and configuration (TDD)
1. **Update `.gitignore`** — keep `phases/` and `.env`, and add `__pycache__/`, `*.pyc`, `.venv/`, and `.pytest_cache/`.
2. **Add `requirements.txt`** — list `requests`, `pandas`, `python-dotenv`, `sqlalchemy`, `psycopg2-binary`, `streamlit`, `fastapi`, `uvicorn`, and `pytest` (unpinned).
3. **Add `.env.example`** — `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY=in`, and `DATABASE_URL=postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`.
4. **Add `README.md`** — short placeholder with project name, one-line description, and quickstart commands.
5. **Create `.venv` and install packages** — `python -m venv .venv` and install `requirements.txt` into `.venv`.
6. **Test first (red): add `tests/test_config.py`** — smoke test asserting `isinstance(src.config.DATABASE_URL, str)` and `bool(src.config.DATABASE_URL.strip())`. Run `pytest` and quote the failing output (`ModuleNotFoundError`).
7. **Add `src/__init__.py` and `src/config.py`** — call `load_dotenv()` and expose `DATABASE_URL` (default `postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`), `ADZUNA_COUNTRY` (default `"in"`), `ADZUNA_APP_ID` (`None` if unset), and `ADZUNA_APP_KEY` (`None` if unset).
8. **Verify (green)** — run `pytest` and `python -c "import src.config"` and quote both passing outputs.

## Unit 2: Docker Postgres and idempotent schema setup
9. **Add `docker-compose.yml`** — service `db`, image `postgres:16`, user `postgres`, password `postgres`, database `jobmarket`, port `127.0.0.1:5432:5432`, named volume `pgdata`.
10. **Add `sql/001_schema.sql`** — exact `raw_jobs`, `job_skills` (`ON DELETE CASCADE`), and `idx_job_skills_skill` definitions using `IF NOT EXISTS`.
11. **Add `scripts/setup_db.py`** — read `sql/001_schema.sql`, apply it inside a SQLAlchemy transaction using `DATABASE_URL` from `src/config.py`, print a confirmation line, and query/print tables in the `public` schema.
12. **Run and verify** — start Postgres with `docker compose up -d db` (running outside the sandbox if Docker config access requires it), run `python scripts/setup_db.py` twice (confirming both succeed), and confirm `raw_jobs` and `job_skills` are listed as existing tables.

## Tests to write and run
- `tests/test_config.py`: smoke test that `src.config.DATABASE_URL` is a non-empty string (TDD: red before `src/config.py`, green after).
- Verification checks: `python -c "import src.config"`, `docker compose up -d db`, `python scripts/setup_db.py` (run twice), a Python/SQL query listing `raw_jobs` and `job_skills`, and full `pytest`.

## What we will not do
- Will not create, open, print, log, or stage `.env` or any Adzuna keys.
- Will not use `localhost` anywhere (only `127.0.0.1`).
- Will not build ingestion, Adzuna API calls, skill extraction, analytics SQL, Streamlit dashboard, or FastAPI code (those belong to later phases).
- Will not add extra libraries or files beyond the Phase 0 list.
