# Code Generation Plan — Phase 1 (JSearch Ingestion)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: JSearch config and client module (TDD)
- [x] **Step 1:** Update `.env.example` to replace `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, and `ADZUNA_COUNTRY` with `RAPIDAPI_KEY=` and `JSEARCH_COUNTRY=in`, keeping `DATABASE_URL` unchanged.
- [x] **Step 2:** Update `src/config.py` to replace the three `ADZUNA_*` variables with `RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY") or None` and `JSEARCH_COUNTRY = os.getenv("JSEARCH_COUNTRY") or "in"`, keeping `DATABASE_URL` unchanged. Do **not** touch `.env` or `tests/test_config.py`.
- [x] **Step 3 (TDD — Red):** Create `tests/test_jsearch.py` testing:
  - `normalise()` maps all JSearch fields to `raw_jobs` columns and sets `source == "jsearch"`
  - `normalise()` falls back from `job_city` to `job_location` when `job_city` is missing/empty
  - `fetch_page()` raises `ValueError` before any HTTP call when `RAPIDAPI_KEY` is missing
  - `fetch_page()` waits `RETRY_WAIT_SECONDS` and retries once on HTTP 429, returning jobs on retry success
  - `fetch_page()` raises `RuntimeError` after repeated HTTP 5xx without leaking the API key or request headers
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 4 (TDD — Green):** Create `src/ingest/__init__.py` and `src/ingest/jsearch.py` implementing `BASE_URL`, `API_HOST`, `RETRY_WAIT_SECONDS = 2`, `fetch_page(query, num_pages, date_posted="all")`, and `normalise(job)`.
- [x] **Step 5:** Run `.\.venv\Scripts\pytest.exe` and `.\.venv\Scripts\python.exe -c "import src.config"`, recording the real passing outputs.

## Unit 2: Ingestion runner, live runs, and duplicate verification
- [x] **Step 6:** Create `src/ingest/run_ingest.py` with:
  - `QUERIES = ["data analyst", "data scientist", "business analyst", "analytics engineer"]`
  - CLI `--pages` (integer `1`–`20`, default `5`)
  - query string `f"{keyword} jobs in India"`
  - skip jobs with missing/blank `job_id` (print skipped count if > 0)
  - SQLAlchemy transactional upsert into `raw_jobs` using `ON CONFLICT (source, source_job_id) DO UPDATE SET ... fetched_at = NOW()`
  - print rows fetched and rows upserted per query, plus total estimated credits used (`num_pages` per successful call).
- [x] **Step 7:** Ensure Postgres is running (`docker compose up -d --wait db`) and run `.\.venv\Scripts\python.exe -m src.ingest.run_ingest --pages 5` (**Run 1**). Record the real output.
- [x] **Step 8:** Query `SELECT COUNT(*) FROM raw_jobs;` and confirm count is `>= 100`. Record the real output.
- [x] **Step 9:** Run `.\.venv\Scripts\python.exe -m src.ingest.run_ingest --pages 5` a second time (**Run 2**), query `SELECT COUNT(*) FROM raw_jobs;` and duplicate check `SELECT COUNT(*) FROM (SELECT source, source_job_id FROM raw_jobs GROUP BY source, source_job_id HAVING COUNT(*) > 1) d;`, confirming no duplicates were added. *(Caught rotating JSearch v2 `job_id` bug, fixed via TDD `stable_job_id()`, deduplicated `366 → 213`, and re-verified with Run 3 proving `duplicate_source_ids = 0` and `duplicate_urls = 0`.)*
- [x] **Step 10:** Run final bare `.\.venv\Scripts\pytest.exe`, double-check `tests/test_config.py` is unchanged, and write `guide-docs/build/test-report.md` quoting every real output (red, then green, plus live runs and SQL counts).

## Success criteria mapped to steps
1. `python -m src.ingest.run_ingest --pages 5` completes and prints per-query counts and credits used → **Step 7**
2. `SELECT COUNT(*) FROM raw_jobs` ≥ 100 after first run → **Step 8**
3. Running the same command a second time adds no duplicate rows → **Step 9**
4. `pytest` passes → **Step 5, Step 10**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 3, Step 5, Step 10**
