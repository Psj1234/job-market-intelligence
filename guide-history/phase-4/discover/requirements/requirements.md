# Requirements — Phase 4 (Dashboard & Deployment)

## Goal
Build a Streamlit dashboard (`src/app/dashboard.py`) backed strictly by the Phase 3 SQL views, verify it locally at `http://127.0.0.1:8501`, deploy it publicly on Streamlit Community Cloud using the student's existing cloud Postgres database (via Secrets), and record the live URL in `README.md`.

## Functional Requirements (with tests)
- **R1. Cloud-ready DB URL resolution:** Read `st.secrets["DATABASE_URL"]` first (safely handling absent `secrets.toml`), else fall back to `src.config.DATABASE_URL`; rewrite `postgres://` or `postgresql://` to `postgresql+psycopg2://`. *Test:* `tests/test_dashboard.py` checks URL normalisation and secret fallback (TDD: red before code, green after).
- **R2. Views-only cached loading:** Query only `v_top_skills`, `v_postings_weekly`, `v_top_skills_by_city`, and `v_company_hiring` (never `raw_jobs` or `job_skills`), cached with `@st.cache_data(ttl=3600)`. *Test:* unit test verifies no raw table names appear in SQL queries.
- **R3. Sidebar filters & empty states:** `city` multi-select (options from `v_top_skills_by_city`, default empty = all cities); `minimum postings` slider (`1` to `max(10, max_postings_seen)`, default `1`) applied to both city-skills and company hiring. Empty filter results show `st.info(...)`, never an exception. *Test:* unit tests for filtering with matching and non-matching inputs + live local check.
- **R4. KPI row, Altair charts & table:** KPIs (`total postings`, `distinct companies`, `top skill`, `SQL share %`) computed from views; Altair charts with title + one-line "so what" caption for top 15 skills (`v_top_skills`), weekly postings (`v_postings_weekly`), and top skills for selected cities (`v_top_skills_by_city`); table for `v_company_hiring`. *Test:* unit tests for KPI math (including empty frames) + local visual/HTTP verification at `http://127.0.0.1:8501`.
- **R5. Public deployment & README:** Deploy on Streamlit Community Cloud (student sets `DATABASE_URL` secret to their populated cloud Postgres DB), verify public URL opens without login, and add the live URL to `README.md` (updating "Adzuna" → "JSearch"). *Test:* verify public URL HTTP response and inspect `README.md`.

## Guardrails
- **Views only:** Never query `raw_jobs` or `job_skills` from `src/app/dashboard.py`.
- **Secret protection:** Never open, print, search, or commit `.env`, `.env.local`, or `.streamlit/secrets.toml`.
- **No crash on empty filters:** Every widget gracefully renders a clear message when filtered DataFrames are empty.
- **Loopback & scope:** Use `127.0.0.1:8501` (never `localhost`); do not touch Phase 0–3 tests or build FastAPI/scheduler code.
