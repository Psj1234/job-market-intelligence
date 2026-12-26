# Test Report — Phase 5 (FastAPI Search API)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_api.py` before `src/api/main.py`)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 21 items / 1 error

=================================== ERRORS ====================================
_____________________ ERROR collecting tests/test_api.py ______________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_api.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_api.py:6: in <module>
    from src.api.main import app, get_db, normalise_database_url
E   ModuleNotFoundError: No module named 'src.api'
=========================== short test summary info ===========================
ERROR tests/test_api.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
========================= 1 warning, 1 error in 3.33s =========================
```

## 2. TDD Green (`tests/test_api.py` after `src/api/main.py` and DB override on 422 tests)

*(Note: on the first green run, the two `422` tests missed `_override_db(MagicMock())`, showing FastAPI resolves `Depends(get_db)` before validation errors. Adding `_override_db(MagicMock())` made all 28 tests 100% database-free.)*

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 28 items

tests/test_api.py::test_normalise_database_url_rewrites_postgres_schemes PASSED [  3%]
tests/test_api.py::test_search_returns_jobs_with_sorted_skills PASSED    [  7%]
tests/test_api.py::test_search_passes_city_and_limit_parameters PASSED   [ 10%]
tests/test_api.py::test_search_returns_422_for_missing_or_empty_q PASSED [ 14%]
tests/test_api.py::test_search_returns_422_for_invalid_limit PASSED      [ 17%]
tests/test_api.py::test_skills_with_and_without_city PASSED              [ 21%]
tests/test_api.py::test_stats_returns_market_summary PASSED              [ 25%]
tests/test_config.py::test_database_url_is_non_empty_string PASSED       [ 28%]
...
tests/test_views_and_checks.py::test_checks_sql_contains_all_four_checks PASSED [100%]

======================== 28 passed, 1 warning in 5.92s ========================
```

`git diff tests/test_config.py tests/test_jsearch.py tests/test_skills.py tests/test_views_and_checks.py tests/test_dashboard.py` → *(empty — untouched).*

## 3. Local `uvicorn` & `curl` verification (`http://127.0.0.1:8000`)

```text
---DOCS---
DOCS_HTTP=200
---SEARCH MISSING Q (422)---
{"detail":[{"type":"missing","loc":["query","q"],"msg":"Field required","input":null}]}
SEARCH_NO_Q_HTTP=422
---SEARCH POWER BI (LIMIT 3)---
[{"job_id":1,"title":"Data Analyst - Data Management, Data Cleaning, Data Visualization","company":"visionary outsourcing services","city":"Gurugram","url":"https://www.shine.com/jobs/data-analyst-data-management-data-cleaning-data-visualization/visionary-outsourcing-services/20445175","posted_at":"2026-12-24T21:00:00Z","skills":["data visualisation","excel","power bi","python","sql","tableau"]},{"job_id":168,"title":"Analytics Engineer II | Bangalore, IN","company":"Swiss Re","city":"Bengaluru","url":"https://www.efinancialcareers.com/jobs-India-Bangalore-Analytics_Engineer_II.id25113654","posted_at":"2026-12-24T00:00:00Z","skills":["azure","etl","git","power bi","python","sql"]},{"job_id":23,"title":"Senior Business Analysts","company":"John Cockerill","city":"India","url":"https://in.linkedin.com/jobs/view/senior-business-analysts-at-john-cockerill-4506191535","posted_at":"2026-12-24T00:00:00Z","skills":["azure","power bi","python","sql"]}]
---SKILLS BENGALURU---
[{"skill":"sql","postings":15},{"skill":"python","postings":14},{"skill":"statistics","postings":8},{"skill":"etl","postings":7},{"skill":"machine learning","postings":7},{"skill":"power bi","postings":7},{"skill":"excel","postings":5},{"skill":"git","postings":5},{"skill":"spark","postings":5},{"skill":"tableau","postings":5},{"skill":"azure","postings":4},{"skill":"pandas","postings":4},{"skill":"aws","postings":3},{"skill":"docker","postings":3},{"skill":"airflow","postings":2},{"skill":"data visualisation","postings":2},{"skill":"dbt","postings":2},{"skill":"deep learning","postings":2},{"skill":"gcp","postings":2},{"skill":"nlp","postings":2},{"skill":"numpy","postings":2},{"skill":"r","postings":2},{"skill":"scikit-learn","postings":2}]
---STATS---
{"total_postings":233,"distinct_companies":215,"earliest_posted_at":"2012-07-27T06:03:35Z","latest_posted_at":"2026-12-25T08:00:00Z","last_ingest_at":"2026-12-25T19:17:27.024519Z"}
```

## 4. Public Render deployment verification

URL: `https://job-market-intelligence-zqzz.onrender.com`

```text
---DOCS---
DOCS_HTTP=200
---STATS---
{"total_postings":233,"distinct_companies":215,"earliest_posted_at":"2012-07-27T06:03:35Z","latest_posted_at":"2026-12-25T08:00:00Z","last_ingest_at":"2026-12-25T19:17:27.024519Z"}
STATS_HTTP=200
---SEARCH MISSING Q (422)---
{"detail":[{"type":"missing","loc":["query","q"],"msg":"Field required","input":null}]}
SEARCH_NO_Q_HTTP=422
---SEARCH POWER BI (LIMIT 2)---
[{"job_id":1,"title":"Data Analyst - Data Management, Data Cleaning, Data Visualization","company":"visionary outsourcing services","city":"Gurugram","url":"https://www.shine.com/jobs/data-analyst-data-management-data-cleaning-data-visualization/visionary-outsourcing-services/20445175","posted_at":"2026-12-24T21:00:00Z","skills":["data visualisation","excel","power bi","python","sql","tableau"]},{"job_id":168,"title":"Analytics Engineer II | Bangalore, IN","company":"Swiss Re","city":"Bengaluru","url":"https://www.efinancialcareers.com/jobs-India-Bangalore-Analytics_Engineer_II.id25113654","posted_at":"2026-12-24T00:00:00Z","skills":["azure","etl","git","power bi","python","sql"]}]
SEARCH_HTTP=200
---SKILLS BENGALURU (TOP)---
[{"skill":"sql","postings":15},{"skill":"python","postings":14},{"skill":"statistics","postings":8},{"skill":"etl","postings":7},{"skill":"machine learning","postings":7},{"skill":"power bi","postings":7},{"skill":"excel","postings":5},{"skill":"git","postings":5},{"skill":"spark","postings":5},{"skill":"tableau","postings":5},{"skill":"azure","postings":4},{"skill":"pandas","postings":4},{"skill":"aws","postings":3},{"skill":"docker","postings":3},{"skill":"airflow","postings":2},{"skill":"data visualisation","postings":2},{"skill":"dbt","postings":2},{"skill":"deep learning","postings":2},{"skill":"gcp","postings":2},{"skill":"nlp","postings":2},{"skill":"numpy","postings":2},{"skill":"r","postings":2},{"skill":"scikit-learn","postings":2}]
SKILLS_HTTP=200
```
