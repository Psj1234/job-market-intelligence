# Test Report — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

## 1. TDD Red (before implementation)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 59 items / 1 error

=================================== ERRORS ====================================
____________ ERROR collecting tests/test_matching_and_tracking.py _____________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_matching_and_tracking.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_matching_and_tracking.py:7: in <module>
    from scripts import evaluate_matching
E   ImportError: cannot import name 'evaluate_matching' from 'scripts' (unknown location)
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\vs\projects\job-market-intelligence\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_matching_and_tracking.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
======================== 1 warning, 1 error in 10.47s =========================
```

## 2. TDD Green (after implementation)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_matching_and_tracking.py::test_score_job_match_full_partial_and_zero_skills PASSED [ 53%]
tests/test_matching_and_tracking.py::test_rank_jobs_orders_descending_and_breaks_ties_with_text PASSED [ 54%]
tests/test_matching_and_tracking.py::test_match_endpoint_returns_ranked_jobs_and_requires_auth PASSED [ 56%]
tests/test_matching_and_tracking.py::test_job_detail_and_extended_search_filters PASSED [ 57%]
tests/test_matching_and_tracking.py::test_go_logs_click_and_redirects_302_safely PASSED [ 59%]
tests/test_matching_and_tracking.py::test_analytics_applies_returns_aggregates_without_pii PASSED [ 60%]
tests/test_matching_and_tracking.py::test_apply_clicks_migration_and_offline_evaluation PASSED [ 62%]
...
======================= 66 passed, 1 warning in 12.58s ========================
```

All 10 earlier test files were untouched (`git diff --name-only` returned empty).

## 3. Offline Evaluation (`precision@10`)

Command: `.\.venv\Scripts\python.exe scripts/evaluate_matching.py` (exit code `0`)

```text
Dataset size: 20 hand-labelled jobs
Hits@10: 10 / 10
Precision@10: 1.00
Top 10 job IDs: [2, 1, 7, 10, 9, 5, 3, 4, 8, 6]
```

*(Note: this clean 20-posting benchmark separates data/BI roles from clearly unrelated categories; real-world `precision@10` on ambiguous adjacent roles will naturally be lower — a great next step is adding harder borderline cases.)*

## 4. Idempotent Migration (run twice)

Command: `.\.venv\Scripts\python.exe scripts/migrate_apply_clicks.py; .\.venv\Scripts\python.exe scripts/migrate_apply_clicks.py` (exit code `0`)

```text
Migration applied from 006_apply_clicks.sql.
apply_clicks row count: 0
Migration applied from 006_apply_clicks.sql.
apply_clicks row count: 0
```

## 5. Live End-to-End API & Postgres Verification (`http://127.0.0.1:8000`)

Command: `.\.venv\Scripts\python.exe verify_phase10.py` (exit code `0`; temporary smoke user and click cleaned up in `finally:`)

```text
MATCH_STATUS: 200
  job_id=42 | 81.3% | Jr Data Analyst (data_analytics) | matched=['excel', 'power bi', 'python', 'sql'] | missing=[] | apply_url=/go/42
  job_id=481 | 78.5% | Junior - Data Analyst| Thane (data_analytics) | matched=['excel', 'power bi', 'sql'] | missing=[] | apply_url=/go/481
  job_id=498 | 77.6% | Data Analyst Intern | Remote Internship (data_analytics) | matched=['excel', 'power bi', 'sql'] | missing=[] | apply_url=/go/498
  job_id=48 | 77.6% | Data Analyst Intern – Python & SQL (data_analytics) | matched=['python', 'sql'] | missing=[] | apply_url=/go/48
  job_id=1141 | 76.3% | Data Analyst (data_analytics) | matched=['power bi', 'python', 'sql'] | missing=[] | apply_url=/go/1141
JOB_DETAIL_STATUS: 200 TITLE: Jr Data Analyst
SEARCH_FILTERED_STATUS: 200 COUNT: 3
GO_STATUS: 302 LOCATION_HAS_HTTP: True
DB_APPLY_CLICK: {'id': 1, 'job_id': 42, 'has_user_id': True}
ANALYTICS_STATUS: 200
ANALYTICS_BODY: {'most_applied_jobs': [{'job_id': 42, 'title': 'Jr Data Analyst', 'company': 'Heads Up For Tails', 'category': 'data_analytics', 'clicks': 1}], 'applies_per_category': [{'category': 'data_analytics', 'clicks': 1}], 'applies_per_day': [{'day': '2026-12-29', 'clicks': 1}]}
```

## 6. `localhost` Check

Command: `git grep -n "localhost" -- src/ scripts/ sql/ tests/` returned no matches (exit code `1`).
