# Test Report — Phase 6 (Automation, Run Logging & Docs)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red — Run logging, schema, dashboard & workflow

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `1`)

```text
tests/test_run_logging.py::test_config_normalise_database_url FAILED     [ 58%]
tests/test_run_logging.py::test_schema_defines_ingest_runs_with_required_columns FAILED [ 61%]
tests/test_run_logging.py::test_log_ingest_run_records_success_and_failure FAILED [ 64%]
tests/test_run_logging.py::test_log_skills_run_records_skills_source FAILED [ 67%]
tests/test_run_logging.py::test_dashboard_format_last_run_handles_datetime_and_none FAILED [ 70%]
tests/test_run_logging.py::test_weekly_workflow_yaml_contains_schedule_secrets_and_steps FAILED [ 73%]
=================== 6 failed, 28 passed, 1 warning in 9.66s ===================
```

## 2. TDD Green — Run logging, schema, dashboard & workflow

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_run_logging.py::test_config_normalise_database_url PASSED     [ 58%]
tests/test_run_logging.py::test_schema_defines_ingest_runs_with_required_columns PASSED [ 61%]
tests/test_run_logging.py::test_log_ingest_run_records_success_and_failure PASSED [ 64%]
tests/test_run_logging.py::test_log_skills_run_records_skills_source PASSED [ 67%]
tests/test_run_logging.py::test_dashboard_format_last_run_handles_datetime_and_none PASSED [ 70%]
tests/test_run_logging.py::test_weekly_workflow_yaml_contains_schedule_secrets_and_steps PASSED [ 73%]
======================== 34 passed, 1 warning in 5.90s ========================
```

## 3. TDD Red & Green — JSearch timeout retry (`60s` + 1 retry)

Caught when GitHub Actions run `52003235470` timed out at `30s` on query 3 (`business analyst jobs in India`).

Red (`.\.venv\Scripts\pytest.exe tests/test_run_logging.py -k timeout -v`, exit code `1`):

```text
E               RuntimeError: JSearch API request failed due to a network error.
FAILED tests/test_run_logging.py::test_fetch_page_retries_once_on_timeout_and_uses_60s_timeout
======================= 1 failed, 6 deselected in 8.15s =======================
```

Green (`.\.venv\Scripts\pytest.exe -v`, exit code `0`):

```text
tests/test_run_logging.py::test_fetch_page_retries_once_on_timeout_and_uses_60s_timeout PASSED [ 74%]
======================== 35 passed, 1 warning in 2.30s ========================
```

## 4. `setup_db.py`, `run_skills.py` & dashboard caption

```text
Schema applied from 001_schema.sql.
Tables in public schema: ingest_runs, job_skills, raw_jobs
Jobs scanned: 233
Skill pairs extracted: 811
Skill rows newly inserted: 0
Jobs with at least one skill: 184 / 233 (79.0%)
Skills found only in title: 1 / 811 (0.1%)
```

Dashboard `AppTest`:

```text
EXCEPTIONS: 0
CAPTIONS: ['Last successful pipeline run: 2026-12-26 19:43:42 UTC', 'SQL leads demand, appearing in 49.8% of tracked postings.']
```

## 5. GitHub Actions workflow runs (`weekly_ingest.yml`)

Command: `gh run list --repo Psj1234/job-market-intelligence --limit 5`

```text
completed	success	Weekly Job Market Ingest	Weekly Job Market Ingest	main	workflow_dispatch	52004191976	2m46s	2026-12-26T20:28:01Z
completed	success	Weekly Job Market Ingest	Weekly Job Market Ingest	main	workflow_dispatch	52003834629	2m42s	2026-12-26T20:24:54Z
completed	failure	Weekly Job Market Ingest	Weekly Job Market Ingest	main	workflow_dispatch	52003235470	2m36s	2026-12-26T20:19:59Z
```

- Run `52003235470` (before fix): timed out at 30s on query 3 (`ingest_runs` row `id=4` recorded `status='failed'` with secret-free error).
- Run `52003834629` (after `4bebf77`): **success** in `2m42s`.
- Run `52004191976` (second manual `workflow_dispatch`): **success** in `2m46s`.

## 6. `ingest_runs` & duplicate verification after both green runs

```text
=== ingest_runs ===
{'id': 1, 'source': 'skills', 'query': 'all_jobs', 'rows_fetched': 233, 'rows_upserted': 0, 'status': 'success', 'error': None}
{'id': 2, 'source': 'jsearch', 'query': 'data analyst jobs in India', 'rows_fetched': 46, 'rows_upserted': 46, 'status': 'success', 'error': None}
{'id': 3, 'source': 'jsearch', 'query': 'data scientist jobs in India', 'rows_fetched': 44, 'rows_upserted': 44, 'status': 'success', 'error': None}
{'id': 4, 'source': 'jsearch', 'query': 'business analyst jobs in India', 'rows_fetched': 0, 'rows_upserted': 0, 'status': 'failed', 'error': 'RuntimeError: JSearch API request failed due to a network error.'}
{'id': 5, 'source': 'jsearch', 'query': 'data analyst jobs in India', 'rows_fetched': 47, 'rows_upserted': 47, 'status': 'success', 'error': None}
{'id': 6, 'source': 'jsearch', 'query': 'data scientist jobs in India', 'rows_fetched': 49, 'rows_upserted': 48, 'status': 'success', 'error': None}
{'id': 7, 'source': 'jsearch', 'query': 'business analyst jobs in India', 'rows_fetched': 44, 'rows_upserted': 41, 'status': 'success', 'error': None}
{'id': 8, 'source': 'jsearch', 'query': 'analytics engineer jobs in India', 'rows_fetched': 45, 'rows_upserted': 43, 'status': 'success', 'error': None}
{'id': 9, 'source': 'skills', 'query': 'all_jobs', 'rows_fetched': 317, 'rows_upserted': 321, 'status': 'success', 'error': None}
{'id': 10, 'source': 'jsearch', 'query': 'data analyst jobs in India', 'rows_fetched': 46, 'rows_upserted': 46, 'status': 'success', 'error': None}
{'id': 11, 'source': 'jsearch', 'query': 'data scientist jobs in India', 'rows_fetched': 47, 'rows_upserted': 47, 'status': 'success', 'error': None}
{'id': 12, 'source': 'jsearch', 'query': 'business analyst jobs in India', 'rows_fetched': 46, 'rows_upserted': 40, 'status': 'success', 'error': None}
{'id': 13, 'source': 'jsearch', 'query': 'analytics engineer jobs in India', 'rows_fetched': 47, 'rows_upserted': 47, 'status': 'success', 'error': None}
{'id': 14, 'source': 'skills', 'query': 'all_jobs', 'rows_fetched': 337, 'rows_upserted': 30, 'status': 'success', 'error': None}
=== counts & duplicates ===
raw_jobs: 337
job_skills: 1162
dup_source_ids: 0
dup_urls: 0
```

## 7. Live links verified

```text
STREAMLIT_STATUS=200 FINAL_URI=https://jobmarketintelligence.streamlit.app/ LENGTH=9782
API_DOCS_HTTP=200
API_STATS_HTTP=200
```
