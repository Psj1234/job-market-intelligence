# Execution Plan — Phase 1 (JSearch Ingestion)

This plan splits Phase 1 into two small units of work, built test-first (TDD) and verified with real output (including bare `pytest`).

## Unit 1: JSearch config and client module (TDD)
1. **Update `.env.example` and `src/config.py`** — replace `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, and `ADZUNA_COUNTRY` with `RAPIDAPI_KEY` (default `None`) and `JSEARCH_COUNTRY` (default `"in"`), keeping `DATABASE_URL` unchanged. Do **not** touch `.env` or `tests/test_config.py`.
2. **Test first (red): create `tests/test_jsearch.py`** — test `normalise()` with a small fake JSearch JSON payload (full field mapping, `source == "jsearch"`, and `job_city` missing → fallback to `job_location`), plus tests for `fetch_page()` (missing `RAPIDAPI_KEY` raises `ValueError` without HTTP call; HTTP 429 retries once after `RETRY_WAIT_SECONDS` and succeeds; repeated 5xx raises `RuntimeError` without leaking the key or headers). Run bare `pytest` and quote the failing output.
3. **Create `src/ingest/__init__.py` and `src/ingest/jsearch.py`** — implement:
   - `BASE_URL = "https://jsearch.p.rapidapi.com/search-v2"`
   - `API_HOST = "jsearch.p.rapidapi.com"`
   - `RETRY_WAIT_SECONDS = 2`
   - `fetch_page(query, num_pages, date_posted="all")` using `requests.get(..., timeout=30)`, headers `X-RapidAPI-Key` and `X-RapidAPI-Host`, params `query`, `country`, `num_pages`, `date_posted`, single retry on HTTP 429 or 5xx, safe error messages without key or headers, returning `data.get("jobs", [])` (from `payload.get("data") or {}`).
   - `normalise(job)` mapping all required fields to `raw_jobs` column names, with `job_city` falling back to `job_location` and `source="jsearch"`.
4. **Verify (green)** — run bare `pytest` and `python -c "import src.config"`, quoting both passing outputs.

## Unit 2: Ingestion runner, live runs, and duplicate check
5. **Create `src/ingest/run_ingest.py`** — define `QUERIES = ["data analyst", "data scientist", "business analyst", "analytics engineer"]`, parse `--pages` (integer 1–20, default `5`), loop over queries calling `fetch_page(f"{keyword} jobs in India", num_pages=pages)`, skip rows missing/blank `job_id` (reporting skipped count), upsert into `raw_jobs` using SQLAlchemy inside a transaction with `ON CONFLICT (source, source_job_id) DO UPDATE SET ... fetched_at = NOW()`, print fetched/upserted counts per query, and print total estimated credits used.
6. **Verify live ingestion** — run `python -m src.ingest.run_ingest --pages 5` (first run), query `SELECT COUNT(*) FROM raw_jobs` (confirm ≥ 100), run `python -m src.ingest.run_ingest --pages 5` a second time, and query `SELECT COUNT(*) FROM raw_jobs` (confirm no duplicates added). Check duplicate count via `GROUP BY source, source_job_id HAVING COUNT(*) > 1`.

## Tests to write and run
- `tests/test_jsearch.py` (TDD: red before `src/ingest/jsearch.py`, green after): `normalise()` field mapping, `job_location` fallback, missing key guard, HTTP 429 single retry success, repeated 5xx error without leaking key/headers.
- Existing `tests/test_config.py` (untouched) run via bare `pytest`.
- Live verification: `python -m src.ingest.run_ingest --pages 5` twice + Postgres count and duplicate check.

## What we will not do
- Will not open, print, search, or edit `.env`, nor log `RAPIDAPI_KEY` or request headers.
- Will not edit `tests/test_config.py` or `sql/001_schema.sql`.
- Will not add `--date-posted`, `--query`, skill extraction, analytics SQL, Streamlit dashboard, or FastAPI code.
- Will not use `localhost` anywhere (only `127.0.0.1`).
