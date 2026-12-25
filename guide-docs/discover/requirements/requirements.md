# Requirements — Phase 0 (Setup)

## Goal
Create the project skeleton and local Postgres database layer so later phases can collect Adzuna job postings, extract skills, and serve a dashboard and API.

## Functional Requirements (with tests)
- **R1. Python environment & dependencies:** `requirements.txt` lists `requests`, `pandas`, `python-dotenv`, `sqlalchemy`, `psycopg2-binary`, `streamlit`, `fastapi`, `uvicorn`, and `pytest` (unpinned), installed into a project `.venv`. *Test:* `pip install -r requirements.txt` succeeds and `.venv/Scripts/python.exe -m pytest` runs.
- **R2. Ignore rules & env template:** `.gitignore` keeps `phases/` and `.env`, and adds `__pycache__/`, `*.pyc`, `.venv/`, and `.pytest_cache/`. `.env.example` defines `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY=in`, and `DATABASE_URL=postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`. *Test:* inspect `.gitignore` and `.env.example` and verify `git status` ignores `.env` and `.venv/`.
- **R3. Docker Postgres service:** `docker-compose.yml` defines service `db` with image `postgres:16`, user `postgres`, password `postgres`, database `jobmarket`, port `127.0.0.1:5432:5432`, and a named volume (`pgdata`). *Test:* `docker compose up -d db` starts the container cleanly.
- **R4. Database schema:** `sql/001_schema.sql` uses `CREATE TABLE IF NOT EXISTS` for `raw_jobs` (exact columns and `UNIQUE (source, source_job_id)`) and `job_skills` (FK to `raw_jobs(id) ON DELETE CASCADE`, composite PK `(job_id, skill)`), plus `CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills (skill);`. *Test:* applying the file twice succeeds and a query lists `raw_jobs` and `job_skills`.
- **R5. Configuration module:** `src/__init__.py` and `src/config.py` load `.env` via `python-dotenv` and expose `DATABASE_URL` (default `postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`), `ADZUNA_COUNTRY` (default `"in"`), `ADZUNA_APP_ID`, and `ADZUNA_APP_KEY` (default `None`). *Test:* TDD smoke test in `tests/test_config.py` checks `src.config.DATABASE_URL` is a non-empty string (red before code, green after), plus `python -c "import src.config"`.
- **R6. Database setup script:** `scripts/setup_db.py` executes `sql/001_schema.sql` inside a SQLAlchemy transaction using `DATABASE_URL` from `src/config.py`, prints confirmation, and prints tables in the `public` schema. *Test:* run twice; both succeed and list `raw_jobs` and `job_skills`.
- **R7. Placeholder README:** `README.md` gives the project name, a one-line description, and quickstart commands. *Test:* inspect `README.md`.

## Guardrails
- **No secret leaks:** Adzuna keys stay only in `.env`. Never hardcode, print, open, or stage `.env`; verify staged files with the key-check command before commit.
- **Loopback only:** Use `127.0.0.1`, never `localhost`, in code, configs, docs, and messages.
- **Safe re-runs (idempotency):** `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS` ensure `scripts/setup_db.py` is safe to run repeatedly.
- **Phase 0 scope only:** Do not add ingestion, skill extraction, dashboard, or API code.
