# Execution Plan — Phase 3 (Analytics SQL & Data Checks)

This plan splits Phase 3 into two small units of work, built test-first (TDD) and verified with bare `pytest` plus real Postgres queries.

## Unit 1: Tests, SQL check parser/runner, and view applier (TDD)
1. **Test first (red): create `tests/test_views_and_checks.py`** — test:
   - `parse_checks(sql_text)` in `scripts/check_data.py` extracts all `-- check: <name>` queries cleanly
   - `run_checks()` returns `0` exit code and prints `PASS` when all checks return `0` violations
   - `run_checks()` returns non-zero exit code (`1`) and prints `FAIL` when any check returns `> 0` violations
   - `sql/002_views.sql` defines all six view names with `CREATE OR REPLACE VIEW` and expected column names in order
   Run bare `pytest` and quote the failing output.
2. **Create `scripts/check_data.py` and `sql/checks.sql`** — implement the four named checks (`no_null_skill`, `no_orphan_job_skills`, `no_negative_counts`, `weekly_buckets_in_order`) in `sql/checks.sql`, and implement `parse_checks()`, `run_checks()`, and CLI exit code handling in `scripts/check_data.py`.
3. **Create `sql/002_views.sql` and `scripts/run_views.py`** — implement all six views (`v_top_skills`, `v_top_skills_by_city`, `v_skill_trend_weekly`, `v_postings_weekly`, `v_salary_by_category`, `v_company_hiring`) reading strictly from `raw_jobs` and `job_skills` with `CREATE OR REPLACE VIEW`, plus `scripts/run_views.py` applying the file inside a SQLAlchemy transaction and printing applied views.
4. **Verify (green)** — run bare `pytest` and confirm all tests pass (including untouched Phase 0–2 tests).

## Unit 2: Live Postgres execution and verification
5. **Apply views twice** — run `python scripts/run_views.py` twice and quote both real outputs.
6. **Verify view counts and sample rows** — run `SELECT COUNT(*)` for all six views plus sample rows from `v_top_skills`, `v_salary_by_category`, and `v_company_hiring` to sanity-check real numbers (`share_pct`, medians, `top_skill` tie-breaking).
7. **Run data checks** — run `python scripts/check_data.py`, confirming exit code `0` and `PASS` for every check. Also test `psql -f sql/checks.sql` once so we know the SQL file runs directly in `psql` too.

## Tests to write and run
- `tests/test_views_and_checks.py` (TDD: red before `scripts/check_data.py` and `sql/002_views.sql`, green after).
- Existing `tests/test_config.py`, `tests/test_jsearch.py`, and `tests/test_skills.py` (untouched), run via bare `pytest`.
- Live Postgres checks: `run_views.py` twice, `SELECT COUNT(*)` + sample rows on all 6 views, and `check_data.py` exiting `0`.

## What we will not do
- Will not alter `raw_jobs`, `job_skills`, or `sql/001_schema.sql`.
- Will not call RapidAPI or touch `.env` (0 API credits used).
- Will not edit Phase 0–2 tests.
- Will not build Streamlit dashboard, FastAPI endpoints, or automation scripts.
- Will not use `localhost` anywhere (only `127.0.0.1`).
