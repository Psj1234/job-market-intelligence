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

## Requirements — Questions, 2026-12-25T10:26:36Z
**Student said:** "proceed"
**Done:** Created `guide-docs/discover/requirements/requirement-verification-questions.md` with 5 questions (A–D + Other, recommended option marked) and 8 explicit assumptions. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student answers in `requirement-verification-questions.md` (or in chat) before drafting `requirements.md`.

## Requirements — Drafted, 2026-12-25T12:09:17Z
**Student said:** "I have answered all the questions. Please continue"
**Done:** Read `requirement-verification-questions.md` (Q1=A, Q2=A, Q3=A, Q4=A, Q5=A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R7 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-25T12:11:34Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: skeleton & config with TDD; Unit 2: Docker Postgres & idempotent schema setup). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Build (Stage 5: Code generation plan).

## Code Generation Plan — Drafted, 2026-12-25T12:14:24Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 13 checkbox steps covering skeleton, `.venv`, TDD (`tests/test_config.py` red then green), Docker Postgres, `sql/001_schema.sql`, `scripts/setup_db.py`, double run, table verification, and test report. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-25T12:20:53Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Completed Steps 1–4 (`.gitignore`, `requirements.txt`, `.env.example`, `README.md`). Proceeding to `.venv` setup, TDD cycle, Docker Postgres, and schema setup.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Blocked on port 5432, 2026-12-25T12:27:00Z
**Student said:** (continuing approved Build stage — waiting for input on port 5432 conflict)
**Done:** Created `.venv` and installed all 9 packages in `requirements.txt`. Ran TDD red test (`ModuleNotFoundError: No module named 'src'`), created `src/__init__.py` and `src/config.py`, ran TDD green test (`1 passed in 0.05s`) and `import src.config OK`. Created `docker-compose.yml`, `sql/001_schema.sql`, and `scripts/setup_db.py`. Pulled `postgres:16` and created volume `pgdata` and container `job-market-intelligence-db-1`, but starting it failed because port `127.0.0.1:5432` is already bound by running Windows service `postgresql-x64-18` (PostgreSQL Server 18).
**Decision:** Waiting for student to choose how to resolve the port 5432 conflict before finishing Steps 12–13.

## Build — Option A selected, service still running, 2026-12-25T12:30:35Z
**Student said:** "A"
**Done:** Retried `docker compose up -d db` and verified `postgresql-x64-18` status. Service is still `Running` on port `5432` (with an established connection on `::1:5432`), so Docker returned the same port-binding error. Did not stop the user's system service automatically.
**Decision:** Waiting for student to stop `postgresql-x64-18` in Administrator PowerShell (or switch to Option B, port `5433`).

## Build — Completed, 2026-12-25T12:35:10Z
**Student said:** "stopped"
**Done:** Started Docker Postgres cleanly (`docker compose up -d --wait db` -> `Healthy`), ran `scripts/setup_db.py` twice (both succeeded and listed `job_skills, raw_jobs`), verified tables/columns/constraints/index with `psql`, ran final `pytest` (`1 passed in 0.04s`), verified zero `localhost` references in project files, checked `git status`, ticked Steps 12–13, and wrote `guide-docs/build/test-report.md`.
**Decision:** Waiting for student to run the Phase 0 done checks by hand and approve moving to Stage 7 (Finish).

## Build — Bug fix from manual check, 2026-12-25T12:43:42Z
**Student said:**
```text
after running pytest, got this error:
==================== test session starts =====================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0

=========================== ERRORS ===========================
___________ ERROR collecting tests/test_config.py ____________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_config.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_config.py:1: in <module>
    import src.config
E   ModuleNotFoundError: No module named 'src'
================== short test summary info ===================
ERROR tests/test_config.py
!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!
====================== 1 error in 0.12s ======================
```
**Done:** Reproduced the failure with bare `.\.venv\Scripts\pytest.exe` (exit error: `ModuleNotFoundError: No module named 'src'`). Explained why (`python -m pytest` puts the repo root on `sys.path`, while bare `pytest` does not unless `tests/` is a package or `pythonpath` is configured). Added empty `tests/__init__.py` so bare `pytest` puts the project root on `sys.path` for this and all future test files.
**Decision:** Re-running bare `pytest` and updating `test-report.md` before asking student to re-check.

## Finish, 2026-12-25T12:50:10Z
**Student said:** "checked and approved"
**Done:** Student ran the manual Phase 0 done checks and approved Finish. Updated `guide-docs/guide-state.md`, staged Phase 0 files, and ran the staged-file key check (no matches).
**Decision:** Ready to commit once the student asks and provides a commit message.

**Retrospective:**
- *What went well:* Following G.U.I.D.E. kept the scope tight, TDD caught the missing `src` module before code was written, and Postgres + idempotent schema setup ran cleanly on `127.0.0.1:5432` after stopping the local PostgreSQL 18 service.
- *What to change in the next phase:* Always run the exact CLI command written in the prompt (for example bare `pytest`, not only `python -m pytest`) during Build so import-path issues are caught before the student's manual check.
