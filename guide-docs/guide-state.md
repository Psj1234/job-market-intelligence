# G.U.I.D.E. State — Phase 3 (Analytics SQL & Data Checks)

- **Current phase:** Phase 3 of 7 — Analytics SQL views and data checks
- **Current stage:** 7. Finish (Deploy) — complete; files staged, key check passed, awaiting commit request and message
- **Next stage:** Commit Phase 3 (only when student asks, with their message), then begin Phase 4 (Dashboard)

## Stages completed
- [x] 1. Start (2026-12-26T05:21:31Z) — Phase 2 notes archived to `guide-history/phase-2/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T05:44:04Z)
- [x] 3. User stories — skipped (not requested for Phase 3)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T05:45:39Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T05:46:41Z)
- [x] 6. Code and test run (Build) — Steps 1–9 complete (`run_views.py` twice, all 6 views non-empty, `check_data.py` exit `0`, `16 passed in 0.55s`)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; key check run on staged files (2026-12-26T05:51:44Z)

## Decisions recorded
- Q1: A (`share_pct` over all `raw_jobs` postings, rounded to 1 decimal place)
- Q2: A (`raw_jobs.location` directly as `city`, excluding `NULL`/blank)
- Q3: A (`WHERE posted_at IS NOT NULL`, `date_trunc('week', posted_at)::date`, ordered ascending)
- Q4: A (`WHERE salary_min IS NOT NULL OR salary_max IS NOT NULL`, `PERCENTILE_CONT(0.5)` rounded to 2 decimals)
- Q5: A (all non-null companies with `LEFT JOIN`; ties broken alphabetically by `skill ASC`)
- Q6: A (four named `SELECT` queries tagged `-- check: <name>` in `sql/checks.sql`, each returning violation count)
