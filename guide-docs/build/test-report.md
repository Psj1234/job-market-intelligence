# Test Report — Phase 6 (Automation, Run Logging & Docs — In Progress)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_run_logging.py` before implementation)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `1`)

```text
tests/test_run_logging.py::test_config_normalise_database_url FAILED     [ 58%]
tests/test_run_logging.py::test_schema_defines_ingest_runs_with_required_columns FAILED [ 61%]
tests/test_run_logging.py::test_log_ingest_run_records_success_and_failure FAILED [ 64%]
tests/test_run_logging.py::test_log_skills_run_records_skills_source FAILED [ 67%]
tests/test_run_logging.py::test_dashboard_format_last_run_handles_datetime_and_none FAILED [ 70%]
tests/test_run_logging.py::test_weekly_workflow_yaml_contains_schedule_secrets_and_steps FAILED [ 73%]
...
E       AttributeError: module 'src.config' has no attribute 'normalise_database_url'
E       AssertionError: assert 'CREATE TABLE IF NOT EXISTS ingest_runs' in 'CREATE TABLE IF NOT EXISTS raw_jobs ...'
E       AttributeError: module 'src.ingest.run_ingest' has no attribute 'log_ingest_run'
E       AttributeError: module 'src.transform.run_skills' has no attribute 'log_skills_run'
E       AttributeError: module 'src.app.dashboard' has no attribute 'format_last_run'
E       FileNotFoundError: [Errno 2] No such file or directory: 'D:\\vs\\projects\\job-market-intelligence\\.github\\workflows\\weekly_ingest.yml'
=================== 6 failed, 28 passed, 1 warning in 9.66s ===================
```

## 2. TDD Green (after implementation + batched `execute_values` in `run_skills.py`)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_run_logging.py::test_config_normalise_database_url PASSED     [ 58%]
tests/test_run_logging.py::test_schema_defines_ingest_runs_with_required_columns PASSED [ 61%]
tests/test_run_logging.py::test_log_ingest_run_records_success_and_failure PASSED [ 64%]
tests/test_run_logging.py::test_log_skills_run_records_skills_source PASSED [ 67%]
tests/test_run_logging.py::test_dashboard_format_last_run_handles_datetime_and_none PASSED [ 70%]
tests/test_run_logging.py::test_weekly_workflow_yaml_contains_schedule_secrets_and_steps PASSED [ 73%]
...
======================== 34 passed, 1 warning in 5.90s ========================
```

`git diff tests/test_config.py tests/test_jsearch.py tests/test_skills.py tests/test_views_and_checks.py tests/test_dashboard.py tests/test_api.py` → *(empty — untouched).*

## 3. `setup_db.py`, `run_skills.py`, `ingest_runs` & dashboard caption

```text
Schema applied from 001_schema.sql.
Tables in public schema: ingest_runs, job_skills, raw_jobs
```

```text
Jobs scanned: 233
Skill pairs extracted: 811
Skill rows newly inserted: 0
Jobs with at least one skill: 184 / 233 (79.0%)
Skills found only in title: 1 / 811 (0.1%)
---INGEST_RUNS & STATS---
=== ingest_runs ===
{'id': 1, 'started_at': datetime.datetime(2026, 12, 26, 19, 43, 38, 858335, tzinfo=datetime.timezone.utc), 'finished_at': datetime.datetime(2026, 12, 26, 19, 43, 42, 357905, tzinfo=datetime.timezone.utc), 'source': 'skills', 'query': 'all_jobs', 'rows_fetched': 233, 'rows_upserted': 0, 'status': 'success', 'error': None}
```

Dashboard `AppTest`:

```text
EXCEPTIONS: 0
CAPTIONS: ['Last successful pipeline run: 2026-12-26 19:43:42 UTC', 'SQL leads demand, appearing in 49.8% of tracked postings.']
```

## 4. Both live links verified

```text
STREAMLIT_STATUS=200 FINAL_URI=https://jobmarketintelligence.streamlit.app/ LENGTH=9782
API_DOCS_HTTP=200
{"total_postings":233,"distinct_companies":215,"earliest_posted_at":"2012-07-27T06:03:35Z","latest_posted_at":"2026-12-25T08:00:00Z","last_ingest_at":"2026-12-25T19:17:27.024519Z"}
API_STATS_HTTP=200
```

## 5. GitHub Actions runs (pending)

Waiting for student to add `DATABASE_URL` and `RAPIDAPI_KEY` repository secrets, push `.github/workflows/weekly_ingest.yml`, and run two green `workflow_dispatch` runs.
