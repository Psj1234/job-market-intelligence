# Execution Plan — Phase 6 (Automation, Run Logging & Docs)

This plan splits Phase 6 into two small units of work, built test-first (TDD) and verified with bare `pytest`, real Postgres outputs, both live URLs, and two green GitHub Actions runs.

## Unit 1: `ingest_runs` logging, URL normalisation, dashboard line & workflow (TDD)
1. **Test first (red): create `tests/test_run_logging.py`** — test:
   - `src.config.normalise_database_url()` converts `postgres://` and `postgresql://` to `postgresql+psycopg2://`
   - `sql/001_schema.sql` defines `CREATE TABLE IF NOT EXISTS ingest_runs` with all 9 required columns (`id`, `started_at`, `finished_at`, `source`, `query`, `rows_fetched`, `rows_upserted`, `status`, `error`)
   - `log_ingest_run()` helper in `src/ingest/run_ingest.py` executes a parameterized insert with all expected fields (success & failure)
   - `src/transform/run_skills.py` calls the same run-log insert with `source="skills"`, `query="all_jobs"`, `status="success"`
   - `.github/workflows/weekly_ingest.yml` contains `cron: "30 20 * * 0"`, `workflow_dispatch`, `secrets.DATABASE_URL`, `secrets.RAPIDAPI_KEY`, and all pipeline commands (`setup_db.py`, `run_ingest`, `run_skills`, `run_views.py`, `check_data.py`)
   Run bare `pytest` and quote the failing output.
2. **Update `src/config.py`** — add `normalise_database_url()` and apply it to `DATABASE_URL` so every script and GitHub Actions run works with `postgres://` / `postgresql://` URLs.
3. **Update `sql/001_schema.sql`** — append `CREATE TABLE IF NOT EXISTS ingest_runs (...)` with the exact 9 columns.
4. **Update `src/ingest/run_ingest.py` and `src/transform/run_skills.py`** — log one row per query in `run_ingest.py` (`source="jsearch"`) and one row per run in `run_skills.py` (`source="skills"`, `query="all_jobs"`), catching exceptions to record `status="failed"` with a secret-free error message before re-raising so non-zero exit fails GitHub Actions loudly.
5. **Update `src/app/dashboard.py`** — add cached `load_last_successful_run(database_url)` querying `SELECT MAX(finished_at) FROM ingest_runs WHERE status = 'success'` (outside `VIEW_QUERIES` so `tests/test_dashboard.py` stays untouched) and render a clean caption under the title (gracefully handling `None` or a missing table).
6. **Create `.github/workflows/weekly_ingest.yml`** — weekly schedule `30 20 * * 0` (Monday 02:00 IST) + `workflow_dispatch`, Python `3.12`, `pip install -r requirements.txt`, then `setup_db.py` → `run_ingest --pages 5` → `run_skills` → `run_views.py` → `check_data.py`, passing `DATABASE_URL` and `RAPIDAPI_KEY` solely from repository secrets without echoing them.
7. **Verify locally (green)** — run bare `pytest` (including untouched Phase 0–5 tests), apply `scripts/setup_db.py`, run `python -m src.transform.run_skills` (0 API credits!) and verify rows in `ingest_runs` via SQL, and test `dashboard.py` with `AppTest`.

## Unit 2: Full documentation, live verification & GitHub Actions runs
8. **Query real summary stats from Postgres** — pull fresh verified numbers for the three findings in `README.md` and every bullet in `RESUME_BULLETS.md` (zero invented figures).
9. **Write `README.md`, `RESUME_BULLETS.md`, and `docs/README.md`** — complete all required README sections (question, data source & licence, Mermaid architecture diagram, method, three real-number findings, limits, live links, how to run using `127.0.0.1`).
10. **Verify live links & GitHub Actions** — probe both live URLs, guide the student to add `DATABASE_URL` and `RAPIDAPI_KEY` as GitHub Repository Secrets, push to `main`, and verify the first run and a second manual `workflow_dispatch` run are both green.

## Tests to write and run
- `tests/test_run_logging.py` (TDD: red before implementation, green after).
- Existing Phase 0–5 tests (untouched), run via bare `pytest`.
- Live local `setup_db.py`, `run_skills.py`, `ingest_runs` query, dashboard `AppTest`, both live URL probes, and 2 green GitHub Actions runs.

## What we will not do
- Will not open, print, search, or commit `.env` or `.env.local`, or print any secret in GitHub Actions logs.
- Will not invent any metrics in `README.md` or `RESUME_BULLETS.md`.
- Will not edit Phase 0–5 test files or add features beyond Phase 6.
- Will not use `localhost` anywhere (only `127.0.0.1`).
