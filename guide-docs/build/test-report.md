# Test Report — Phase 7 (v2, Phase 1: Two Sources & Categories)

## 1. TDD Red (before implementation)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 35 items / 1 error

=================================== ERRORS ====================================
___________ ERROR collecting tests/test_freehire_and_categories.py ____________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_freehire_and_categories.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_freehire_and_categories.py:4: in <module>
    from src.ingest import categories, dedupe, freehire
E   ImportError: cannot import name 'categories' from 'src.ingest' (D:\vs\projects\job-market-intelligence\src\ingest\__init__.py)
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\vs\projects\job-market-intelligence\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_freehire_and_categories.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
======================== 1 warning, 1 error in 10.60s =========================
```

## 2. TDD Green (after implementation)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 42 items

tests/test_api.py::test_normalise_database_url_rewrites_postgres_schemes PASSED [  2%]
tests/test_api.py::test_search_returns_jobs_with_sorted_skills PASSED    [  4%]
tests/test_api.py::test_search_passes_city_and_limit_parameters PASSED   [  7%]
tests/test_api.py::test_search_returns_422_for_missing_or_empty_q PASSED [  9%]
tests/test_api.py::test_search_returns_422_for_invalid_limit PASSED      [ 11%]
tests/test_api.py::test_skills_with_and_without_city PASSED              [ 14%]
tests/test_api.py::test_stats_returns_market_summary PASSED              [ 16%]
tests/test_config.py::test_database_url_is_non_empty_string PASSED       [ 19%]
tests/test_dashboard.py::test_normalise_database_url_rewrites_postgres_schemes PASSED [ 21%]
tests/test_dashboard.py::test_compute_kpis_from_views_and_empty_frames PASSED [ 23%]
tests/test_dashboard.py::test_filter_city_skills_handles_all_subset_and_empty PASSED [ 26%]
tests/test_dashboard.py::test_filter_companies_handles_threshold_and_empty PASSED [ 28%]
tests/test_dashboard.py::test_queries_read_only_from_views_never_raw_tables PASSED [ 30%]
tests/test_freehire_and_categories.py::test_categories_map_and_weekly_rotation PASSED [ 33%]
tests/test_freehire_and_categories.py::test_normalise_skill_handles_aliases_and_slugs PASSED [ 35%]
tests/test_freehire_and_categories.py::test_normalise_freehire_maps_fields_strips_html_and_normalises_skills PASSED [ 38%]
tests/test_freehire_and_categories.py::test_fetch_freehire_jobs_pages_until_limit PASSED [ 40%]
tests/test_freehire_and_categories.py::test_dedupe_keys_normalise_urls_and_tcl PASSED [ 42%]
tests/test_freehire_and_categories.py::test_migration_sql_adds_job_type_and_guards_backfill PASSED [ 45%]
tests/test_freehire_and_categories.py::test_workflow_runs_migration_freehire_and_rotated_jsearch PASSED [ 47%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 50%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 52%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 54%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 57%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [ 59%]
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id PASSED [ 61%]
tests/test_run_logging.py::test_config_normalise_database_url PASSED     [ 64%]
tests/test_run_logging.py::test_schema_defines_ingest_runs_with_required_columns PASSED [ 66%]
tests/test_run_logging.py::test_log_ingest_run_records_success_and_failure PASSED [ 69%]
tests/test_run_logging.py::test_log_skills_run_records_skills_source PASSED [ 71%]
tests/test_run_logging.py::test_dashboard_format_last_run_handles_datetime_and_none PASSED [ 73%]
tests/test_run_logging.py::test_weekly_workflow_yaml_contains_schedule_secrets_and_steps PASSED [ 76%]
tests/test_run_logging.py::test_fetch_page_retries_once_on_timeout_and_uses_60s_timeout PASSED [ 78%]
tests/test_skills.py::test_skill_patterns_match_exact_24_skills PASSED   [ 80%]
tests/test_skills.py::test_extract_skills_handles_variants_and_case PASSED [ 83%]
tests/test_skills.py::test_extract_skills_respects_word_boundaries_and_capital_r PASSED [ 85%]
tests/test_skills.py::test_extract_job_skills_handles_none_and_tracks_title_only PASSED [ 88%]
tests/test_views_and_checks.py::test_parse_checks_extracts_named_queries PASSED [ 90%]
tests/test_views_and_checks.py::test_run_checks_returns_zero_when_all_pass PASSED [ 92%]
tests/test_views_and_checks.py::test_run_checks_returns_nonzero_when_any_fails PASSED [ 95%]
tests/test_views_and_checks.py::test_views_sql_defines_all_six_views_idempotently PASSED [ 97%]
tests/test_views_and_checks.py::test_checks_sql_contains_all_four_checks PASSED [100%]

======================== 42 passed, 1 warning in 2.45s ========================
```

Earlier Phase 0–6 test files untouched (`git diff --name-only tests/test_config.py tests/test_jsearch.py tests/test_skills.py tests/test_views_and_checks.py tests/test_dashboard.py tests/test_api.py tests/test_run_logging.py` returned empty).

## 3. Idempotent Migration (run twice)

Command: `.\.venv\Scripts\python.exe scripts/migrate_v2.py; .\.venv\Scripts\python.exe scripts/migrate_v2.py` (exit code `0`)

```text
Migration applied from 003_v2_categories.sql.
Categories: [('data_analytics', 408)]
Job types: [('Full–time', 390), ('Contractor', 8), ('Internship', 7), ('Part-time', 2), ('Full–time and Internship', 1)]
Migration applied from 003_v2_categories.sql.
Categories: [('data_analytics', 408)]
Job types: [('Full–time', 390), ('Contractor', 8), ('Internship', 7), ('Part-time', 2), ('Full–time and Internship', 1)]
```

## 4. `freehire` Ingestion (8 categories, 0 JSearch credits)

Command: `.\.venv\Scripts\python.exe -m src.ingest.freehire --limit-per-category 100` (exit code `0`)

```text
freehire [data_analytics] 'data analyst': fetched 100, inserted 92, deduped 8
freehire [software_engineering] 'software engineer': fetched 100, inserted 88, deduped 12
freehire [marketing] 'marketing': fetched 100, inserted 97, deduped 3
freehire [sales] 'sales': fetched 100, inserted 96, deduped 4
freehire [finance] 'finance': fetched 100, inserted 98, deduped 2
freehire [hr] 'human resources': fetched 100, inserted 100, deduped 0
freehire [design] 'designer': fetched 100, inserted 95, deduped 5
freehire [operations] 'operations': fetched 100, inserted 100, deduped 0
freehire done. Total fetched: 800, inserted: 766, deduped: 34.
```

## 5. Views, Data Quality Checks & SQL Verification

Commands: `scripts/run_views.py`, `scripts/check_data.py`, and `verify_phase7.py` (exit code `0`)

```text
Views applied from 002_views.sql.
Views in public schema: v_company_hiring, v_postings_weekly, v_salary_by_category, v_skill_trend_weekly, v_top_skills, v_top_skills_by_city
PASS no_null_skill (0 violations)
PASS no_orphan_job_skills (0 violations)
PASS no_negative_counts (0 violations)
PASS weekly_buckets_in_order (0 violations)
SOURCES: [('freehire', 766), ('jsearch', 408)]
CATEGORIES: [('data_analytics', 500), ('marketing', 106), ('hr', 98), ('design', 95), ('software_engineering', 88), ('finance', 88), ('sales', 86), ('operations', 81), ('financial_services', 5), ('solutions_engineering', 5), ('project_management', 4), ('industrial_engineering', 4), ('retail', 4), ('recruiting', 3), ('business_analysis', 2), ('support', 2), ('frontend', 1), ('system_administration', 1), ('logistics', 1)]
DISTINCT_CATEGORIES: 19
JSEARCH_NULL_JOB_TYPE: 0
EMPLOYMENT_TYPE_LEFT_IN_CATEGORY: 0
CROSS_SOURCE_DUPS_SIMPLE: 0 []
CROSS_SOURCE_DUPS_STRICT: 0 []
INTRA_SOURCE_TCL_DUPS: [('jsearch', 1)]
JOB_SKILLS_COUNT: 5621
TOP_10_SKILLS: [('sql', 300), ('python', 265), ('excel', 197), ('power bi', 151), ('machine learning', 126), ('statistics', 113), ('ai', 113), ('azure', 108), ('tableau', 102), ('aws', 92)]
FREEHIRE_NORMALISED_SKILLS_SAMPLE: [('power bi', 55), ('google sheets', 42), ('data analytics', 28), ('data visualisation', 25), ('a/b testing', 6)]
FREEHIRE_INGEST_RUNS: [('freehire', 'operations:operations', 100, 100, 'success'), ('freehire', 'design:designer', 100, 95, 'success'), ('freehire', 'hr:human resources', 100, 100, 'success'), ('freehire', 'finance:finance', 100, 98, 'success'), ('freehire', 'sales:sales', 100, 96, 'success'), ('freehire', 'marketing:marketing', 100, 97, 'success'), ('freehire', 'software_engineering:software engineer', 100, 88, 'success'), ('freehire', 'data_analytics:data analyst', 100, 92, 'success')]
```

Note: `INTRA_SOURCE_TCL_DUPS: [('jsearch', 1)]` reflects 1 pre-existing intra-JSearch duplicate pair from v1; cross-source duplicates between `jsearch` and `freehire` are `0` under both simple whitespace-normalised and strict alphanumeric-normalised matching.

## 6. `localhost` Check

Command: `git grep -n "localhost" -- src/ scripts/ sql/ tests/ .github/ README.md` returned no matches (exit code `1`).
