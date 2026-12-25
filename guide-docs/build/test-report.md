# Test Report — Phase 1 (JSearch Ingestion)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red — Initial `tests/test_jsearch.py` (before `src/ingest/jsearch.py`)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 1 item / 1 error

=================================== ERRORS ====================================
___________________ ERROR collecting tests/test_jsearch.py ____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_jsearch.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_jsearch.py:5: in <module>
    from src.ingest import jsearch
E   ModuleNotFoundError: No module named 'src.ingest'
=========================== short test summary info ===========================
ERROR tests/test_jsearch.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 1.23s ===============================
```

## 2. TDD Green — After implementing `src/ingest/jsearch.py`

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 6 items

tests/test_config.py::test_database_url_is_non_empty_string PASSED       [ 16%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 33%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 50%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 66%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 83%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [100%]

============================== 6 passed in 0.87s ==============================
```

Command: `.\.venv\Scripts\python.exe -c "import src.config"` (exit code `0`)

```text
import src.config OK
```

## 3. Live Ingestion Run 1 & Count

Command: `.\.venv\Scripts\python.exe -m src.ingest.run_ingest --pages 5` (exit code `0`)

```text
Query 'data analyst jobs in India': fetched 47, upserted 47
Query 'data scientist jobs in India': fetched 44, upserted 44
Query 'business analyst jobs in India': fetched 46, upserted 46
Query 'analytics engineer jobs in India': fetched 48, upserted 48
Done. Total fetched: 185, total upserted: 185.
Estimated credits used: 20
---COUNT AFTER RUN 1---
 raw_jobs_count 
----------------
            185
(1 row)
```

## 4. Live Ingestion Run 2 (exposed rotating JSearch v2 `job_id` bug)

Command: `.\.venv\Scripts\python.exe -m src.ingest.run_ingest --pages 5` (exit code `0`)

```text
Query 'data analyst jobs in India': fetched 43, upserted 43
Query 'data scientist jobs in India': fetched 47, upserted 47
Query 'business analyst jobs in India': fetched 44, upserted 44
Query 'analytics engineer jobs in India': fetched 47, upserted 47
Done. Total fetched: 181, total upserted: 181.
Estimated credits used: 20
---COUNT & DUPLICATES AFTER RUN 2---
 raw_jobs_count 
----------------
            366
(1 row)

 duplicate_keys 
----------------
              0
(1 row)
```

Root-cause check on `raw_jobs`:

```text
 dup_title_company_groups 
--------------------------
                      142
(1 row)

 dup_url_groups 
----------------
            142
(1 row)

total rows: 366 unique raw job_id: 366 unique decoded prefix: 213 non-base64: 0
```

JSearch `/search-v2` encodes `job_id` in base64 as `<stable_id>:<per_request_token>:<checksum>`, so identical postings arrived with different full `job_id` strings on every call.

## 5. TDD Red — Rotating `job_id` test (`stable_job_id`)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `1`)

```text
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id FAILED [100%]

================================== FAILURES ===================================
______ test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id ______
...
>       assert row_1["source_job_id"] == "MKYt4-Hlp6f8faCTAAAAAA=="
E       AssertionError: assert 'TUtZdDQtSGxw...BOjEwZTE4M2Ix' == 'MKYt4-Hlp6f8faCTAAAAAA=='
E         
E         - MKYt4-Hlp6f8faCTAAAAAA==
E         + TUtZdDQtSGxwNmY4ZmFDVEFBQUFBQT09OnRva2VuT25lQUFBOjEwZTE4M2Ix

tests\test_jsearch.py:124: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id
========================= 1 failed, 6 passed in 1.42s =========================
```

## 6. TDD Green — After adding `stable_job_id()` to `src/ingest/jsearch.py`

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 7 items

tests/test_config.py::test_database_url_is_non_empty_string PASSED       [ 14%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 28%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 42%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 57%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 71%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [ 85%]
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id PASSED [100%]

============================== 7 passed in 0.71s ==============================
```

`git diff tests/test_config.py` → *(empty — untouched).*

## 7. Deduplication of existing rows & Live Verification Run 3

Existing `raw_jobs` cleanup:

```text
before=366, deleted_dups=153, updated_ids=213, after=213
```

Live verification Run 3 (`.\.venv\Scripts\python.exe -m src.ingest.run_ingest --pages 5`, exit code `0`):

```text
 count_before |      max_fetched_before       
--------------+-------------------------------
          213 | 2026-12-25 19:12:54.096336+00
(1 row)

Query 'data analyst jobs in India': fetched 40, upserted 39
Query 'data scientist jobs in India': fetched 46, upserted 46
Query 'business analyst jobs in India': fetched 46, upserted 44
Query 'analytics engineer jobs in India': fetched 46, upserted 46
Done. Total fetched: 178, total upserted: 175.
Estimated credits used: 20
---AFTER VERIFICATION RUN---
 count_after 
-------------
         233
(1 row)

 duplicate_source_ids 
----------------------
                    0
(1 row)

 duplicate_urls 
----------------
              0
(1 row)
```

Total estimated credits used across Phase 1 verification (3 live runs × 20): **60** of 200 monthly free credits.
155 existing rows were updated in place (including 3 intra-query duplicates deduplicated before SQL upsert), 20 newly appeared Google for Jobs postings were inserted (`213 + 20 = 233`), with **0 duplicate `source_job_id`s** and **0 duplicate URLs**.
