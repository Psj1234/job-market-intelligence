# Code Generation Plan — Phase 4 (Dashboard & Deployment)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Dashboard module and local verification (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_dashboard.py` testing:
  - `normalise_database_url()` rewrites `postgres://` and `postgresql://` to `postgresql+psycopg2://` and leaves `postgresql+psycopg2://` unchanged
  - `compute_kpis()` returns exact `(total_postings, distinct_companies, top_skill, sql_share_pct)` and safely handles empty DataFrames
  - `filter_city_skills()` handles empty selection (= all cities), multi-city filtering, minimum postings threshold, and empty results
  - `filter_companies()` filters by `min_postings` and handles empty results
  - SQL queries in `src/app/dashboard.py` read strictly from the four views (`v_top_skills`, `v_postings_weekly`, `v_top_skills_by_city`, `v_company_hiring`) and never reference `raw_jobs` or `job_skills`
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 2 (TDD — Green):** Create `src/app/__init__.py` and `src/app/dashboard.py` with:
  - `normalise_database_url()` and `get_database_url()` (checks `st.secrets["DATABASE_URL"]` safely, falls back to `src.config.DATABASE_URL`)
  - `@st.cache_data(ttl=3600)` view loaders for `v_top_skills`, `v_postings_weekly`, `v_top_skills_by_city`, `v_company_hiring`
  - pure helper functions `compute_kpis()`, `filter_city_skills()`, `filter_companies()`
  - sidebar `city` multi-select (default empty = all cities) and `minimum postings` slider (`1` to `max(10, max_postings_seen)`, default `1`)
  - KPI row (`Total postings`, `Distinct companies`, `Top skill`, `SQL share`)
  - three Altair charts (each with title and one-line "so what" caption) + `v_company_hiring` table
  - `st.info(...)` empty-filter messages (no exceptions)
- [x] **Step 3:** Run `.\.venv\Scripts\pytest.exe -v` (confirm all tests pass, including untouched Phase 0–3 tests).
- [x] **Step 4:** Verify `streamlit run src/app/dashboard.py --server.address 127.0.0.1 --server.port 8501` serves `HTTP 200`, and verify empty-filter rendering raises no exception.

## Unit 2: Streamlit Community Cloud deployment and `README.md`
- [x] **Step 5:** Synced verified local data (`233` jobs, `811` skill links) to the remote DB (0 API credits) and student deployed `src/app/dashboard.py` on Streamlit Community Cloud at `https://jobmarketintelligence.streamlit.app/`.
- [x] **Step 6:** Verified the live public URL returns `HTTP 200` with no redirect (`https://jobmarketintelligence.streamlit.app/`), updated `README.md` with the **"Live Dashboard"** section and `"JSearch"` wording, and wrote `guide-docs/build/test-report.md` quoting every real output (red, then green, local server check, empty-filter check, remote DB sync, and live URL check).

## Success criteria mapped to steps
1. `streamlit run src/app/dashboard.py` opens at `http://127.0.0.1:8501` and every filter works → **Step 4**
2. A public URL opens without login — print the URL → **Step 5, Step 6**
3. No exception when a filter matches nothing → **Step 1, Step 2, Step 4**
4. `pytest` passes → **Step 3**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 3, Step 6**
