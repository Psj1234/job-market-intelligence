# G.U.I.D.E. State — Phase 6 (Automation, Run Logging & Docs)

- **Current phase:** Phase 6 of 7 — Run logging, weekly GitHub Actions, README & resume bullets
- **Current stage:** 6. Code and test run (Build) — Steps 1–10 complete; paused for Step 11 (GitHub secrets + 2 green Actions runs)
- **Next stage:** Verify both GitHub Actions runs are green, finalize `test-report.md`, then Stage 7 (Finish)

## Stages completed
- [x] 1. Start (2026-12-26T19:26:59Z) — Phase 5 notes archived to `guide-history/phase-5/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T19:33:41Z)
- [x] 3. User stories — skipped (not requested for Phase 6)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T19:38:09Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T19:39:01Z)
- [ ] 6. Code and test run (Build) — Steps 1–10 complete (`34 passed in 5.90s`, `ingest_runs` populated, dashboard caption live, `README.md` / `RESUME_BULLETS.md` / `docs/README.md` written, both live URLs HTTP `200`); awaiting Step 11 GitHub Actions runs
- [ ] 7. Finish (Deploy)

## Decisions recorded
- Q1: A (add `CREATE TABLE IF NOT EXISTS ingest_runs (...)` to `sql/001_schema.sql`)
- Q2: A (log one row per query in `run_ingest.py` and one row per run in `run_skills.py`, including failed status with secret-free error)
- Q3: A (add `normalise_database_url()` in `src/config.py`)
- Q4: A (show `"Last successful pipeline run: ..."` caption under dashboard title, cached 1h, outside `VIEW_QUERIES`)
- Q5: A (`.github/workflows/weekly_ingest.yml` on `30 20 * * 0` + `workflow_dispatch`, Python `3.12`, running setup → ingest `--pages 5` → skills → views → checks)
- Q6: A (create `docs/README.md` listing screenshots to capture; avoid broken image links)
