# Requirements — Phase 3 (Analytics SQL & Data Checks)

## Goal
Create six read-only PostgreSQL analytics views over `raw_jobs` and `job_skills`, an idempotent script to apply them, SQL data-quality checks, and a script that runs the checks and exits non-zero on failure.

## Functional Requirements (with tests)
- **R1. Analytics views (`sql/002_views.sql`):** Define all six views with `CREATE OR REPLACE VIEW` reading only from `raw_jobs` and `job_skills`:
  - `v_top_skills(skill, postings, share_pct)` — `share_pct` = % of **all** `raw_jobs` postings rounded to 1 decimal place.
  - `v_top_skills_by_city(city, skill, postings)` — uses `raw_jobs.location` (excluding `NULL`/blank) as `city`.
  - `v_skill_trend_weekly(week, skill, postings)` — `date_trunc('week', posted_at)::date` for `posted_at IS NOT NULL`, ordered by `week ASC`.
  - `v_postings_weekly(week, postings)` — `date_trunc('week', posted_at)::date` for `posted_at IS NOT NULL`, ordered by `week ASC`.
  - `v_salary_by_category(category, median_salary_min, median_salary_max, n_postings)` — filters `WHERE salary_min IS NOT NULL OR salary_max IS NOT NULL`; medians via `PERCENTILE_CONT(0.5)` rounded to 2 decimals.
  - `v_company_hiring(company, postings, top_skill)` — all non-null companies (`LEFT JOIN` so 0-skill companies show `top_skill = NULL`); ties broken alphabetically by `skill ASC`.
  - *Test:* `SELECT COUNT(*)` returns `> 0` for all six views; `tests/test_views_and_checks.py` checks existence and exact column names.
- **R2. View applier (`scripts/run_views.py`):** Applies `sql/002_views.sql` inside a SQLAlchemy transaction using `src.config.DATABASE_URL`, safe to run twice. *Test:* run twice; both succeed.
- **R3. Data checks (`sql/checks.sql`):** Four named `SELECT` queries tagged `-- check: <name>`, each returning an integer violation count (`0` = `PASS`): `no_null_skill`, `no_orphan_job_skills`, `no_negative_counts`, `weekly_buckets_in_order`. *Test:* runnable in `psql` and via `scripts/check_data.py`.
- **R4. Check runner (`scripts/check_data.py`):** Parses and executes each named query in `sql/checks.sql`, prints `PASS`/`FAIL` per check (with violation count), and exits non-zero if any fails. *Test:* TDD unit tests in `tests/test_views_and_checks.py` (red before code, green after) covering parser and non-zero exit on violation; live run exits `0` with all checks `PASS`.

## Guardrails
- **Tables untouched:** Views read only from `raw_jobs` and `job_skills`; never alter `sql/001_schema.sql`.
- **Idempotency:** `CREATE OR REPLACE VIEW` makes repeated `run_views.py` calls safe.
- **Scope & safety:** Do not modify Phase 0–2 tests or `.env`; use `127.0.0.1` only; 0 RapidAPI credits used.
