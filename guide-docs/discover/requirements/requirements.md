# Requirements — Phase 6 (Automation, Run Logging & Docs)

## Goal
Add `ingest_runs` pipeline logging across ingestion, skill enrichment, and the dashboard; automate the weekly pipeline via GitHub Actions (Monday 02:00 IST); and finalize the portfolio documentation (`README.md`, `RESUME_BULLETS.md`, and `docs/README.md`) using real database numbers only.

## Functional Requirements (with tests)
- **R1. URL normalisation in `src/config.py`:** Add `normalise_database_url()` so `DATABASE_URL` always uses `postgresql+psycopg2://` across all CLI scripts and GitHub Actions. *Test:* unit test in `tests/test_run_logging.py` checks `postgres://` and `postgresql://` rewrites.
- **R2. `ingest_runs` table & logging:** Add `CREATE TABLE IF NOT EXISTS ingest_runs (id BIGSERIAL PRIMARY KEY, started_at TIMESTAMPTZ NOT NULL, finished_at TIMESTAMPTZ, source TEXT NOT NULL, query TEXT, rows_fetched INT, rows_upserted INT, status TEXT NOT NULL, error TEXT)` to `sql/001_schema.sql`. Log one row per query in `src/ingest/run_ingest.py` (`source="jsearch"`) and one row per run in `src/transform/run_skills.py` (`source="skills"`, `query="all_jobs"`), recording `"success"` or `"failed"` with a secret-free error message. *Test:* `tests/test_run_logging.py` (TDD: red before code, green after) checks SQL schema and logging helpers; live local run shows rows in `ingest_runs`.
- **R3. Dashboard freshness line:** In `src/app/dashboard.py`, add cached `load_last_successful_run(database_url)` (`@st.cache_data(ttl=3600)`) querying `MAX(finished_at) FROM ingest_runs WHERE status = 'success'` (outside `VIEW_QUERIES` so `tests/test_dashboard.py` stays untouched and passing) and show it directly under the title (gracefully displaying `"No successful run logged yet."` if `None` or table missing). *Test:* unit test + `AppTest` check.
- **R4. Weekly GitHub Actions workflow:** Create `.github/workflows/weekly_ingest.yml` running on `schedule: cron: "30 20 * * 0"` (Monday 02:00 IST) and `workflow_dispatch`, Python `3.12`, running `setup_db.py` → `run_ingest.py --pages 5` → `run_skills.py` → `run_views.py` → `check_data.py`, reading `DATABASE_URL` and `RAPIDAPI_KEY` from repository secrets without printing them. *Test:* YAML structure check in `tests/test_run_logging.py`; student runs two green `workflow_dispatch` runs on GitHub.
- **R5. Docs & resume bullets:** Complete `README.md` (question, data source & licence, Mermaid architecture diagram, method, three findings with real numbers, limits, live links, how to run), write `RESUME_BULLETS.md` (real numbers only), and add `docs/README.md` listing screenshots to capture (`dashboard.png`, `api-docs.png`, `actions-green.png`). *Test:* verify real numbers match Postgres queries and both live links open.

## Guardrails
- **No secret leaks:** Never print, log, or store `RAPIDAPI_KEY` or `DATABASE_URL` in workflow logs, `ingest_runs.error`, or docs.
- **Real numbers only:** Every stat in `README.md` and `RESUME_BULLETS.md` comes directly from live Postgres output.
- **Existing tests untouched:** Keep Phase 0–5 tests unchanged and passing with bare `pytest`.
- **Credit budget:** Weekly cron (`~20` credits/run ≈ `~80/month`, safely within the `200`-credit free tier).
