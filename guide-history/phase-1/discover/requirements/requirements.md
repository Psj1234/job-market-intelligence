# Requirements — Phase 1 (JSearch Ingestion)

## Goal
Replace Adzuna settings with JSearch (RapidAPI) settings and build a repeatable ingestion pipeline that fetches India data-role job postings for four queries and upserts them into `raw_jobs` without duplicates.

## Functional Requirements (with tests)
- **R1. JSearch configuration:** Replace `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, and `ADZUNA_COUNTRY` in `.env.example` and `src/config.py` with `RAPIDAPI_KEY` (default `None`) and `JSEARCH_COUNTRY` (default `"in"`), keeping `DATABASE_URL` unchanged (student updates `.env` manually). *Test:* `tests/test_config.py` (unedited) and `python -c "import src.config"` pass.
- **R2. JSearch client (`fetch_page`):** `src/ingest/jsearch.py` sends `GET https://jsearch.p.rapidapi.com/search-v2` with headers `X-RapidAPI-Key` and `X-RapidAPI-Host: jsearch.p.rapidapi.com`, params `query`, `country`, `num_pages`, `date_posted="all"`, and `timeout=30`. Missing `RAPIDAPI_KEY` raises `ValueError` before any HTTP call. On HTTP 429 or 5xx, waits 2 seconds and retries once, then raises `RuntimeError` with status code only. *Test:* unit test with mocked HTTP response verifies retry/error handling without leaking keys.
- **R3. Normalisation (`normalise`):** Maps `job_id` → `source_job_id`, `job_title` → `title`, `employer_name` → `company`, `job_city` (fallback `job_location`) → `location`, `job_description` → `description`, `job_min_salary` → `salary_min`, `job_max_salary` → `salary_max`, `job_employment_type` → `category`, `job_posted_at_datetime_utc` → `posted_at`, `job_apply_link` → `url`, and sets `source="jsearch"`. *Test:* `tests/test_jsearch.py` (TDD: red before code, green after) checks field mapping and `job_location` fallback.
- **R4. Runner & CLI (`src/ingest/run_ingest.py`):** Runs `QUERIES = ["data analyst", "data scientist", "business analyst", "analytics engineer"]` with query text `f"{keyword} jobs in India"`, `--pages` (integer 1–20, default `5`), skips jobs missing/blank `job_id` (reporting skipped count), upserts into `raw_jobs` with `ON CONFLICT (source, source_job_id) DO UPDATE SET ... fetched_at = NOW()`, prints fetched/upserted counts per query, and prints estimated credits used (`num_pages` per successful call). *Test:* live runs twice with `--pages 5`; `SELECT COUNT(*) FROM raw_jobs` ≥ 100 after run 1 and unchanged (no duplicates) after run 2.

## Guardrails
- **Secret protection:** Never open, print, log, or edit `.env`; never include `RAPIDAPI_KEY` or request headers in logs, prints, or exceptions.
- **No duplicates:** PostgreSQL `UNIQUE (source, source_job_id)` plus `ON CONFLICT ... DO UPDATE` enforces idempotency.
- **Credit safety:** Validate `--pages` in `[1, 20]` and avoid unnecessary retries (at most 1 retry on 429/5xx).
- **Phase 1 scope:** Do not edit `tests/test_config.py`, do not change `sql/001_schema.sql`, and do not build skills, analytics SQL, dashboard, or API code.
