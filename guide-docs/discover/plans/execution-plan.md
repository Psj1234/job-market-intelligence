# Execution Plan — Phase 4 (Dashboard & Deployment)

This plan splits Phase 4 into two small units of work, built test-first (TDD) and verified with bare `pytest`, local Streamlit server checks, and a live Streamlit Community Cloud URL.

## Unit 1: Dashboard module and local verification (TDD)
1. **Test first (red): create `tests/test_dashboard.py`** — test:
   - `normalise_database_url(url)` converts `postgres://` and `postgresql://` prefixes to `postgresql+psycopg2://` while leaving `postgresql+psycopg2://` unchanged
   - `compute_kpis(top_skills_df, company_df)` returns exact `(total_postings, distinct_companies, top_skill, sql_share_pct)` and handles empty DataFrames cleanly (`0`, `0`, `"N/A"`, `0.0`)
   - `filter_city_skills(df, selected_cities, min_postings)` handles empty city selection (= all cities), multi-city filtering, minimum postings threshold, and empty results
   - `filter_companies(df, min_postings)` filters by `min_postings` and handles empty results
   - SQL query constants in `src/app/dashboard.py` reference only the four views (`v_top_skills`, `v_postings_weekly`, `v_top_skills_by_city`, `v_company_hiring`) and never `raw_jobs` or `job_skills`
   Run bare `pytest` and quote the failing output (`ModuleNotFoundError`).
2. **Create `src/app/__init__.py` and `src/app/dashboard.py`** — implement:
   - `normalise_database_url()` and `get_database_url()` (checks `st.secrets["DATABASE_URL"]` safely first, falls back to `src.config.DATABASE_URL`)
   - `@st.cache_data(ttl=3600)` loader functions querying strictly the four views
   - pure helper functions `compute_kpis()`, `filter_city_skills()`, `filter_companies()`
   - sidebar `city` multi-select (default empty = all cities) and `minimum postings` slider (`1` to `max(10, max_postings_seen)`, default `1`)
   - KPI row (`Total postings`, `Distinct companies`, `Top skill`, `SQL share`)
   - three Altair charts (each with title + one-line "so what" caption): top 15 skills, weekly postings trend, top skills for selected cities
   - company hiring table (`v_company_hiring`)
   - clear `st.info(...)` messages whenever any filter matches no rows
3. **Verify (green)** — run bare `pytest` (including untouched Phase 0–3 tests) and verify `streamlit run src/app/dashboard.py --server.address 127.0.0.1 --server.port 8501` serves `HTTP 200` with no errors (and check empty-filter execution via Streamlit `AppTest` or smoke test).

## Unit 2: Streamlit Community Cloud deployment and `README.md`
4. **Deploy on Streamlit Community Cloud** — guide the student through deploying `src/app/dashboard.py` from `https://github.com/Psj1234/job-market-intelligence.git` with their existing cloud Postgres `DATABASE_URL` set in Streamlit Secrets (never committing `.env`, `.env.local`, or `secrets.toml`).
5. **Verify public URL & update `README.md`** — once the student provides the live URL, verify it responds without login, add the **"Live Dashboard"** section to `README.md`, and update `"Adzuna"` → `"JSearch"`. Record all real outputs in `guide-docs/build/test-report.md`.

## Tests to write and run
- `tests/test_dashboard.py` (TDD: red before `src/app/dashboard.py`, green after).
- Existing Phase 0–3 tests (untouched), run via bare `pytest`.
- Local server check at `http://127.0.0.1:8501` + empty-filter smoke test + live public URL check.

## What we will not do
- Will not open, print, search, or commit `.env`, `.env.local`, or `.streamlit/secrets.toml`.
- Will not touch `raw_jobs`, `job_skills`, `sql/001_schema.sql`, `sql/002_views.sql`, or Phase 0–3 tests.
- Will not modify untracked `schema.sql` or uncommitted `.gitignore`.
- Will not build FastAPI endpoints (Phase 5) or automation scheduler (Phase 6).
- Will not use `localhost` anywhere (only `127.0.0.1`).
