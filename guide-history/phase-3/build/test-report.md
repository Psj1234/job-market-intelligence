# Test Report — Phase 3 (Analytics SQL & Data Checks)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_views_and_checks.py` before `scripts/check_data.py`)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 11 items / 1 error

=================================== ERRORS ====================================
_______________ ERROR collecting tests/test_views_and_checks.py _______________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_views_and_checks.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_views_and_checks.py:4: in <module>
    from scripts import check_data
E   ImportError: cannot import name 'check_data' from 'scripts' (unknown location)
=========================== short test summary info ===========================
ERROR tests/test_views_and_checks.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 1.68s ===============================
```

## 2. TDD Green (after creating `sql/checks.sql`, `scripts/check_data.py`, `sql/002_views.sql`, `scripts/run_views.py`)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 16 items

tests/test_config.py::test_database_url_is_non_empty_string PASSED       [  6%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 12%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 18%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 25%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 31%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [ 37%]
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id PASSED [ 43%]
tests/test_skills.py::test_skill_patterns_match_exact_24_skills PASSED   [ 50%]
tests/test_skills.py::test_extract_skills_handles_variants_and_case PASSED [ 56%]
tests/test_skills.py::test_extract_skills_respects_word_boundaries_and_capital_r PASSED [ 62%]
tests/test_skills.py::test_extract_job_skills_handles_none_and_tracks_title_only PASSED [ 68%]
tests/test_views_and_checks.py::test_parse_checks_extracts_named_queries PASSED [ 75%]
tests/test_views_and_checks.py::test_run_checks_returns_zero_when_all_pass PASSED [ 81%]
tests/test_views_and_checks.py::test_run_checks_returns_nonzero_when_any_fails PASSED [ 87%]
tests/test_views_and_checks.py::test_views_sql_defines_all_six_views_idempotently PASSED [ 93%]
tests/test_views_and_checks.py::test_checks_sql_contains_all_four_checks PASSED [100%]

============================= 16 passed in 0.55s ==============================
```

`git diff tests/test_config.py tests/test_jsearch.py tests/test_skills.py` → *(empty — untouched).*

## 3. Running `scripts/run_views.py` twice (idempotency)

```text
---RUN VIEWS 1---
Views applied from 002_views.sql.
Views in public schema: v_company_hiring, v_postings_weekly, v_salary_by_category, v_skill_trend_weekly, v_top_skills, v_top_skills_by_city
---RUN VIEWS 2---
Views applied from 002_views.sql.
Views in public schema: v_company_hiring, v_postings_weekly, v_salary_by_category, v_skill_trend_weekly, v_top_skills, v_top_skills_by_city
```

## 4. Row counts, sample rows & verified columns (`psql`)

```text
      view_name       | count 
----------------------+-------
 v_top_skills         |    24
 v_top_skills_by_city |   395
 v_skill_trend_weekly |   212
 v_postings_weekly    |    28
 v_salary_by_category |     1
 v_company_hiring     |   215
(6 rows)

      skill       | postings | share_pct 
------------------+----------+-----------
 sql              |      116 |      49.8
 python           |      110 |      47.2
 machine learning |       65 |      27.9
 power bi         |       49 |      21.0
 statistics       |       48 |      20.6
(5 rows)

 category  | median_salary_min | median_salary_max | n_postings 
-----------+-------------------+-------------------+------------
 Full–time |         700000.00 |        1500000.00 |         18
(1 row)

     company     | postings |    top_skill     
-----------------+----------+------------------
 EXL             |        4 | sql
 Tiger Analytics |        4 | python
 IBM             |        3 | sql
 Amazon Music    |        2 | sql
 Amgen           |        2 | machine learning
(5 rows)

      table_name      |                          columns                           
----------------------+------------------------------------------------------------
 v_company_hiring     | company, postings, top_skill
 v_postings_weekly    | week, postings
 v_salary_by_category | category, median_salary_min, median_salary_max, n_postings
 v_skill_trend_weekly | week, skill, postings
 v_top_skills         | skill, postings, share_pct
 v_top_skills_by_city | city, skill, postings
(6 rows)
```

## 5. Data checks (`scripts/check_data.py` and direct `psql`)

Command: `.\.venv\Scripts\python.exe scripts/check_data.py`

```text
PASS no_null_skill (0 violations)
PASS no_orphan_job_skills (0 violations)
PASS no_negative_counts (0 violations)
PASS weekly_buckets_in_order (0 violations)
CHECK_DATA_EXIT=0
```

Direct `psql` check (`Get-Content sql/checks.sql -Raw | docker compose exec -T db psql -U postgres -d jobmarket`):

```text
 violations 
------------
          0
(1 row)

 violations 
------------
          0
(1 row)

 violations 
------------
          0
(1 row)

 violations 
------------
          0
(1 row)
```
