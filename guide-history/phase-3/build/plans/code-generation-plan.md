# Code Generation Plan — Phase 3 (Analytics SQL & Data Checks)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Tests, data checks, and analytics views (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_views_and_checks.py` testing:
  - `parse_checks(sql_text)` in `scripts/check_data.py` extracts `-- check: <name>` blocks cleanly
  - `run_checks()` returns `0` and prints `PASS` when every check returns `0` violations
  - `run_checks()` returns `1` (non-zero) and prints `FAIL` when any check returns `> 0` violations
  - `sql/002_views.sql` defines all six required views with `CREATE OR REPLACE VIEW` and exact column names (`v_top_skills`, `v_top_skills_by_city`, `v_skill_trend_weekly`, `v_postings_weekly`, `v_salary_by_category`, `v_company_hiring`)
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 2:** Create `sql/checks.sql` with four named `SELECT` violation-count checks (`-- check: no_null_skill`, `-- check: no_orphan_job_skills`, `-- check: no_negative_counts`, `-- check: weekly_buckets_in_order`).
- [x] **Step 3:** Create `scripts/check_data.py` to parse `sql/checks.sql`, execute each check via SQLAlchemy using `src.config.DATABASE_URL`, print `PASS`/`FAIL` with violation counts, and exit non-zero if any check fails.
- [x] **Step 4:** Create `sql/002_views.sql` defining all six views with `CREATE OR REPLACE VIEW` reading strictly from `raw_jobs` and `job_skills` (matching decisions Q1–Q5).
- [x] **Step 5:** Create `scripts/run_views.py` to apply `sql/002_views.sql` inside a SQLAlchemy transaction using `src.config.DATABASE_URL` and print the applied views.
- [x] **Step 6 (TDD — Green):** Run `.\.venv\Scripts\pytest.exe -v` and confirm all tests pass (including untouched Phase 0–2 tests).

## Unit 2: Live Postgres execution and verification
- [x] **Step 7:** Ensure Postgres is healthy (`docker compose up -d --wait db`), run `.\.venv\Scripts\python.exe scripts/run_views.py` **twice**. Record both real outputs.
- [x] **Step 8:** Query `SELECT COUNT(*)` for all six views plus sample rows from `v_top_skills`, `v_salary_by_category`, and `v_company_hiring`, and verify exact column names in Postgres (`information_schema.columns`).
- [x] **Step 9:** Run `.\.venv\Scripts\python.exe scripts/check_data.py` (confirm exit code `0` and every check `PASS`), and write `guide-docs/build/test-report.md` quoting every real output (red, then green, plus live runs and SQL outputs).

## Success criteria mapped to steps
1. `python scripts/run_views.py` succeeds, twice → **Step 7**
2. Every view returns rows; show `SELECT COUNT(*)` for each → **Step 8**
3. `python scripts/check_data.py` exits 0 and prints each check PASS → **Step 9**
4. `pytest` passes → **Step 6, Step 9**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 6, Step 9**
