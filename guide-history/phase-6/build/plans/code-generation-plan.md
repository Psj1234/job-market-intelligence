# Code Generation Plan — Phase 6 (Automation, Run Logging & Docs)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Run logging, URL normalisation, dashboard line & workflow (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_run_logging.py` testing:
  - `src.config.normalise_database_url()` rewrites `postgres://` and `postgresql://` → `postgresql+psycopg2://`
  - `sql/001_schema.sql` contains `CREATE TABLE IF NOT EXISTS ingest_runs` with all 9 columns (`id`, `started_at`, `finished_at`, `source`, `query`, `rows_fetched`, `rows_upserted`, `status`, `error`)
  - `log_ingest_run()` in `src/ingest/run_ingest.py` inserts a run row cleanly (success and failure)
  - `log_skills_run()` in `src/transform/run_skills.py` inserts a run row with `source="skills"` and `query="all_jobs"`
  - `src/app/dashboard.py` defines `format_last_run()` handling `datetime` and `None` cleanly
  - `.github/workflows/weekly_ingest.yml` defines `cron: "30 20 * * 0"`, `workflow_dispatch`, `secrets.DATABASE_URL`, `secrets.RAPIDAPI_KEY`, and all pipeline commands
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 2:** Update `src/config.py` with `normalise_database_url()` applied to `DATABASE_URL`.
- [x] **Step 3:** Update `sql/001_schema.sql` adding `CREATE TABLE IF NOT EXISTS ingest_runs (...)`.
- [x] **Step 4:** Update `src/ingest/run_ingest.py` and `src/transform/run_skills.py` to log `started_at`, `finished_at`, `source`, `query`, `rows_fetched`, `rows_upserted`, `status`, and secret-free `error` into `ingest_runs` (re-raising on error so workflow fails on non-zero exit). *(Also upgraded `run_skills.py` to batched `execute_values` so remote runs finish in ~3.5s instead of minutes.)*
- [x] **Step 5:** Update `src/app/dashboard.py` with cached `load_last_successful_run(database_url)` (outside `VIEW_QUERIES` so `tests/test_dashboard.py` remains untouched) and `format_last_run()` shown cleanly under the dashboard title.
- [x] **Step 6:** Create `.github/workflows/weekly_ingest.yml` (Monday 02:00 IST = `30 20 * * 0` UTC + `workflow_dispatch`, Python `3.12`, secrets strictly from GitHub Repository Secrets, never printed).
- [x] **Step 7 (TDD — Green):** Run `.\.venv\Scripts\pytest.exe -v` (confirm all tests pass, including untouched Phase 0–5 tests).
- [x] **Step 8:** Run `scripts/setup_db.py` and `python -m src.transform.run_skills` locally (and on the configured remote DB, 0 API credits), then query `SELECT * FROM ingest_runs ORDER BY id;` and verify dashboard `AppTest` shows `"Last successful pipeline run:"`.

## Unit 2: Documentation, live verification & GitHub Actions runs
- [x] **Step 9:** Query fresh summary stats from Postgres (skills share, city counts, salary median, weekly span, total rows) so every finding and bullet uses **real numbers only**.
- [x] **Step 10:** Write complete `README.md` (question, data source & licence, Mermaid architecture diagram, method, three findings with real numbers, limits, live links, how to run using `127.0.0.1`), `RESUME_BULLETS.md` (real numbers only), and `docs/README.md` (screenshots list).
- [x] **Step 11:** Verified both live links (Streamlit HTTP `200`, Render `/docs` & `/stats` HTTP `200`), pushed workflow (`da67fa6`) + timeout-retry fix (`4bebf77`), verified **two green GitHub Actions runs** (`52003834629` and `52004191976`), verified `14` rows in `ingest_runs`, `raw_jobs=337`, `job_skills=1162`, `dup_source_ids=0`, `dup_urls=0`, and wrote final `guide-docs/build/test-report.md`.

## Success criteria mapped to steps
1. After a local run, `ingest_runs` has rows — show query output → **Step 8**
2. GitHub Actions workflow green on first run and second manual `workflow_dispatch` → **Step 11**
3. README complete and both live links open → **Step 10, Step 11**
4. `pytest` passes → **Step 7**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 7, Step 11**
