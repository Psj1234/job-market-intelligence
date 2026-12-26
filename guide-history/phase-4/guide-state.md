# G.U.I.D.E. State — Phase 4 (Dashboard & Deployment)

- **Current phase:** Phase 4 of 7 — Streamlit dashboard and public deployment
- **Current stage:** 7. Finish (Deploy) — complete; committing with student's message `phase 4: Streamlit dashboard deployed`
- **Next stage:** Begin Phase 5 (FastAPI search API)

## Stages completed
- [x] 1. Start (2026-12-26T14:30:45Z) — Phase 3 notes archived to `guide-history/phase-3/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T14:59:56Z)
- [x] 3. User stories — skipped (not requested for Phase 4)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T15:01:07Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T15:02:07Z)
- [x] 6. Code and test run (Build) — Steps 1–6 complete (`21 passed in 5.39s`, `127.0.0.1:8501` HTTP `200`, remote DB synced `233`/`811` with `check_data.py` exit `0`, live URL `https://jobmarketintelligence.streamlit.app/` HTTP `200`, `README.md` updated)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; ready for key check and commit (2026-12-26T18:06:14Z)

## Decisions recorded
- Q1: C (student already has a populated cloud Postgres DB; synced verified `233`/`811` rows to remote DB with 0 API credits)
- Q2: A (`st.secrets["DATABASE_URL"]` first with safe fallback to `src.config.DATABASE_URL`; rewrite `postgres://` / `postgresql://` → `postgresql+psycopg2://`)
- Q3: A (`minimum postings` slider applies to both `v_top_skills_by_city` and `v_company_hiring`, range `1` to `max(10, max_postings_seen)`)
- Q4: A (`city` multi-select defaults to empty = all cities)
- Q5: A (Altair charts via `st.altair_chart`, no extra dependencies)
- Q6: A (add "Live Dashboard" section with URL in `README.md` and update "Adzuna" → "JSearch")
