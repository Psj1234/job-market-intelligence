# Code Generation Plan — Phase 0 (Setup)

Each step will be checked off as it runs in Stage 6 (Code and test run). Tests are written and run **before** the code they check (red, then green).

## Unit 1: Project skeleton and configuration (TDD)
- [x] **Step 1:** Update `.gitignore` to keep `phases/` and `.env`, and add `__pycache__/`, `*.pyc`, `.venv/`, and `.pytest_cache/`.
- [x] **Step 2:** Create `requirements.txt` with `requests`, `pandas`, `python-dotenv`, `sqlalchemy`, `psycopg2-binary`, `streamlit`, `fastapi`, `uvicorn`, and `pytest` (unpinned).
- [x] **Step 3:** Create `.env.example` with `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY=in`, and `DATABASE_URL=postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`.
- [x] **Step 4:** Create placeholder `README.md` with project name, one-line description, and quickstart commands (using `127.0.0.1`, never `localhost`).
- [x] **Step 5:** Create virtual environment `.venv` (`python -m venv .venv`) and install `requirements.txt` into `.venv`.
- [x] **Step 6 (TDD — Red):** Create `tests/test_config.py` with a smoke test asserting `src.config.DATABASE_URL` is a non-empty string. Run `.venv\Scripts\python.exe -m pytest` and record the real failing output.
- [x] **Step 7 (TDD — Green):** Create `src/__init__.py` and `src/config.py` (loads `.env` via `python-dotenv`, exposes `DATABASE_URL`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY` with safe local defaults for `DATABASE_URL` and `ADZUNA_COUNTRY` and `None` for the two Adzuna keys).
- [x] **Step 8:** Run `.venv\Scripts\python.exe -m pytest` and `.venv\Scripts\python.exe -c "import src.config"`, recording the real passing outputs.

## Unit 2: Docker Postgres and idempotent schema setup
- [x] **Step 9:** Create `docker-compose.yml` defining service `db` (`postgres:16`, user `postgres`, password `postgres`, database `jobmarket`, port `127.0.0.1:5432:5432`, named volume `pgdata`).
- [x] **Step 10:** Create `sql/001_schema.sql` with exact `CREATE TABLE IF NOT EXISTS` statements for `raw_jobs` and `job_skills` (with `ON DELETE CASCADE`) plus `CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills (skill);`.
- [x] **Step 11:** Create `scripts/setup_db.py` to apply `sql/001_schema.sql` inside a SQLAlchemy transaction using `DATABASE_URL` from `src/config.py`, print confirmation, and print the tables found in the `public` schema.
- [x] **Step 12:** Start Postgres with `docker compose up -d db` (running outside the sandbox if needed for Docker config access), wait briefly if Postgres is still initializing, and run `.venv\Scripts\python.exe scripts/setup_db.py` **twice**. Record both real outputs.
- [x] **Step 13:** Run an explicit query (Python/SQLAlchemy or `psql`) listing `raw_jobs` and `job_skills` as existing tables, run final `.venv\Scripts\python.exe -m pytest`, and record the real outputs in a short test report (`guide-docs/build/test-report.md`).

## Success criteria mapped to steps
1. `docker compose up -d db` starts Postgres, and `python scripts/setup_db.py` run twice succeeds → **Step 12**
2. Query lists `raw_jobs` and `job_skills` as existing tables → **Step 13**
3. `python -c "import src.config"` loads without error → **Step 8**
4. `pytest` passes → **Step 8, Step 13**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 6, Step 8, Step 13**
