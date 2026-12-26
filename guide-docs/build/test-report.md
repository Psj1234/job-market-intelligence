# Test Report — Phase 4 (Dashboard & Deployment — In Progress)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_dashboard.py` before `src/app/dashboard.py`)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 16 items / 1 error

=================================== ERRORS ====================================
__________________ ERROR collecting tests/test_dashboard.py ___________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_dashboard.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_dashboard.py:3: in <module>
    from src.app import dashboard
E   ModuleNotFoundError: No module named 'src.app'
=========================== short test summary info ===========================
ERROR tests/test_dashboard.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 1.69s ===============================
```

## 2. TDD Green (`tests/test_dashboard.py` after `src/app/dashboard.py`)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 21 items

tests/test_config.py::test_database_url_is_non_empty_string PASSED       [  4%]
tests/test_dashboard.py::test_normalise_database_url_rewrites_postgres_schemes PASSED [  9%]
tests/test_dashboard.py::test_compute_kpis_from_views_and_empty_frames PASSED [ 14%]
tests/test_dashboard.py::test_filter_city_skills_handles_all_subset_and_empty PASSED [ 19%]
tests/test_dashboard.py::test_filter_companies_handles_threshold_and_empty PASSED [ 23%]
tests/test_dashboard.py::test_queries_read_only_from_views_never_raw_tables PASSED [ 28%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 33%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 38%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 42%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 47%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [ 52%]
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id PASSED [ 57%]
tests/test_skills.py::test_skill_patterns_match_exact_24_skills PASSED   [ 61%]
tests/test_skills.py::test_extract_skills_handles_variants_and_case PASSED [ 66%]
tests/test_skills.py::test_extract_skills_respects_word_boundaries_and_capital_r PASSED [ 71%]
tests/test_skills.py::test_extract_job_skills_handles_none_and_tracks_title_only PASSED [ 76%]
tests/test_views_and_checks.py::test_parse_checks_extracts_named_queries PASSED [ 80%]
tests/test_views_and_checks.py::test_run_checks_returns_zero_when_all_pass PASSED [ 85%]
tests/test_views_and_checks.py::test_run_checks_returns_nonzero_when_any_fails PASSED [ 90%]
tests/test_views_and_checks.py::test_views_sql_defines_all_six_views_idempotently PASSED [ 95%]
tests/test_views_and_checks.py::test_checks_sql_contains_all_four_checks PASSED [100%]

============================= 21 passed in 5.39s ==============================
```

`git diff tests/test_config.py tests/test_jsearch.py tests/test_skills.py tests/test_views_and_checks.py` → *(empty — untouched).*

## 3. Local Streamlit server probe (`http://127.0.0.1:8501`)

```text
HEALTH_STATUS=200 BODY=ok
PAGE_STATUS=200 LENGTH=2943
```

## 4. AppTest checks (empty remote DB & populated local DB)

On currently configured remote database (`src.config.DATABASE_URL`, host not local — `raw_jobs=0`, `job_skills=0`, all views `0`):

```text
TARGET HOST IS LOCAL: False
raw_jobs -> 0
job_skills -> 0
v_top_skills -> 0
v_postings_weekly -> 0
v_top_skills_by_city -> 0
v_company_hiring -> 0
```

```text
DEFAULT EXCEPTIONS: 0 []
METRICS: [('Total postings', '0'), ('Distinct companies', '0'), ('Top skill', 'N/A'), ('SQL share', '0.0%')]
SLIDER RANGE: 1.0 to 10.0
EMPTY FILTER EXCEPTIONS: 0 []
EMPTY FILTER INFO: ['No skill summary data is available yet.', 'No weekly posting dates are available yet.', 'No city-skill rows match your current filters. Try lowering the minimum postings slider or clearing the city selection.', 'No companies match minimum postings >= 10. Lower the slider in the sidebar to see hiring companies.']
```

On populated local Docker Postgres (`127.0.0.1:5432` — `raw_jobs=233`, `job_skills=811`):

```text
DEFAULT EXCEPTIONS: 0 []
METRICS: [('Total postings', '233'), ('Distinct companies', '215'), ('Top skill', 'sql'), ('SQL share', '49.8%')]
CITY OPTIONS COUNT: 48 FIRST 5: ['Ajmer', 'Anywhere', 'Bagaluru', 'Bengaluru', 'Bengaluru, Karnataka   (+2 others)']
SLIDER RANGE: 1.0 to 22.0
FILTERED (Bengaluru, >=2) EXCEPTIONS: 0
FILTERED INFO: []
EMPTY FILTER EXCEPTIONS: 0
EMPTY FILTER INFO: ['No city-skill rows match your current filters. Try lowering the minimum postings slider or clearing the city selection.', 'No companies match minimum postings >= 22. Lower the slider in the sidebar to see hiring companies.']
```

## 5. Public deployment (pending)

Waiting for cloud database data sync (if needed), Streamlit Community Cloud deployment, and live URL verification.
