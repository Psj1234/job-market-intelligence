# Audit Trail — Phase 0 (Setup)

## Start, 2026-12-25T10:21:31Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform is a Python project that will collect data-role job postings in India from the Adzuna API, store them in Postgres, extract the skills each posting asks for, and serve a dashboard and a search API. This is phase 0 of 7.

The repo is empty except for `.agents/rules/guide-workflow.md`. Nothing exists yet: no code, no schema, no database. This phase creates the skeleton every later phase builds on.
</context>

<task>
Create the project skeleton and the database layer: `requirements.txt`, `.env.example`, `.gitignore`, `docker-compose.yml`, `sql/001_schema.sql`, `src/__init__.py`, `src/config.py`, `scripts/setup_db.py`, `tests/test_config.py` and a short `README.md`. Then start Postgres and apply the schema.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- `docker-compose.yml`: service `db`, image `postgres:16`, user `postgres`, password `postgres`, database `jobmarket`, port `5432`, a named volume.
- `sql/001_schema.sql` creates exactly these two tables, with `CREATE TABLE IF NOT EXISTS` so the file can be applied twice:
  - `raw_jobs(id BIGSERIAL PRIMARY KEY, source TEXT NOT NULL, source_job_id TEXT NOT NULL, title TEXT, company TEXT, location TEXT, description TEXT, salary_min NUMERIC, salary_max NUMERIC, category TEXT, posted_at TIMESTAMPTZ, url TEXT, fetched_at TIMESTAMPTZ DEFAULT NOW(), UNIQUE (source, source_job_id))`
  - `job_skills(job_id BIGINT REFERENCES raw_jobs(id) ON DELETE CASCADE, skill TEXT NOT NULL, PRIMARY KEY (job_id, skill))`
  - plus `CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills (skill);`
- `.env.example`: `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY=in`, `DATABASE_URL=postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket`. `.env` is gitignored; the student fills it.
- `src/config.py` loads `.env` with python-dotenv and exposes `DATABASE_URL`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY`.
- `scripts/setup_db.py` applies `sql/001_schema.sql` through SQLAlchemy using `DATABASE_URL` from `src/config.py`; running it twice is safe.
- `requirements.txt` lists what this phase needs: requests, pandas, python-dotenv, sqlalchemy, psycopg2-binary, streamlit, fastapi, uvicorn, pytest.
- `tests/test_config.py`: one smoke test that `src.config.DATABASE_URL` is a non-empty string.
- `README.md`: a short placeholder — project name, one-line description, the quickstart commands. The full README is phase 6.
- `.gitignore`: `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `.pytest_cache/`.
- Use `127.0.0.1`, never `localhost`.
- The Adzuna keys stay in `.env`. Never print, log or write them into any file.
- Do not build anything that belongs to a later phase (ingestion, skills, dashboard, API).
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `docker compose up -d db` starts Postgres, and `python scripts/setup_db.py` creates the tables. Run it twice; both runs succeed.
2. A query (psql or Python) lists `raw_jobs` and `job_skills` as existing tables.
3. `python -c "import src.config"` loads without error.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the project skeleton and the working database setup; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected the repository (found `.agents/rules/guide-workflow.md`, `.gitignore` with `phases/` and `.env`, and `phases/`), checked Python (`3.14.2`) and Docker (`29.8.2`), and created `guide-docs/guide-state.md` and `guide-docs/audit.md`.
**Decision:** Waiting for student go-ahead to move to Stage 2 (Requirements: write verification questions file).
