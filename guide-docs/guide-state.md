# G.U.I.D.E. State — Phase 4 (Dashboard & Deployment)

- **Current phase:** Phase 4 of 7 — Streamlit dashboard and public deployment
- **Current stage:** 6. Code and test run (Build) — Steps 1–4 complete; paused for remote DB data check + Step 5 (Streamlit Community Cloud deployment)
- **Next stage:** Mirror data to cloud DB (if requested), deploy to Streamlit Community Cloud, verify public URL, update `README.md`, then Stage 7 (Finish)

## Stages completed
- [x] 1. Start (2026-12-26T14:30:45Z) — Phase 3 notes archived to `guide-history/phase-3/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T14:59:56Z)
- [x] 3. User stories — skipped (not requested for Phase 4)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T15:01:07Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T15:02:07Z)
- [ ] 6. Code and test run (Build) — Steps 1–4 done (`21 passed in 5.39s`, `127.0.0.1:8501` HTTP `200`, empty filter `0` exceptions); Steps 5–6 awaiting cloud DB check + Streamlit Cloud deploy
- [ ] 7. Finish (Deploy)

## Decisions recorded
- Q1: C (student already has a populated cloud Postgres DB; will add `DATABASE_URL` in Streamlit Cloud Secrets)
- Q2: A (`st.secrets["DATABASE_URL"]` first with safe fallback to `src.config.DATABASE_URL`; rewrite `postgres://` / `postgresql://` → `postgresql+psycopg2://`)
- Q3: A (`minimum postings` slider applies to both `v_top_skills_by_city` and `v_company_hiring`, range `1` to `max(10, max_postings_seen)`)
- Q4: A (`city` multi-select defaults to empty = all cities)
- Q5: A (Altair charts via `st.altair_chart`, no extra dependencies)
- Q6: A (add "Live Dashboard" section with URL in `README.md` and update "Adzuna" → "JSearch")
