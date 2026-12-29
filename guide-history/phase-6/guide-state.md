# G.U.I.D.E. State — Phase 6 (Automation, Run Logging & Docs)

- **Current phase:** Phase 6 of 7 — Run logging, weekly GitHub Actions, README & resume bullets (FINAL PHASE)
- **Current stage:** 7. Finish (Deploy) — complete; committing with student's message `phase 6: run logging, weekly workflow and README`
- **Next stage:** All phases (0–6) complete!

## Stages completed
- [x] 1. Start (2026-12-26T19:26:59Z) — Phase 5 notes archived to `guide-history/phase-5/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T19:33:41Z)
- [x] 3. User stories — skipped (not requested for Phase 6)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T19:38:09Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T19:39:01Z)
- [x] 6. Code and test run (Build) — Steps 1–11 complete (`35 passed in 2.30s`, 14 `ingest_runs` rows, 2 green GitHub Actions runs `52003834629` & `52004191976`, `raw_jobs=337`, `job_skills=1162`, `dup_source_ids=0`, `dup_urls=0`)
- [x] 7. Finish (Deploy) — `README.md` & `RESUME_BULLETS.md` updated to verified `337`-posting snapshot; audit retrospective and state updated; ready for key check and commit (2026-12-27T06:19:35Z)

## Decisions recorded
- Q1: A (add `CREATE TABLE IF NOT EXISTS ingest_runs (...)` to `sql/001_schema.sql`)
- Q2: A (log one row per query in `run_ingest.py` and one row per run in `run_skills.py`, including failed status with secret-free error)
- Q3: A (add `normalise_database_url()` in `src/config.py`)
- Q4: A (show `"Last successful pipeline run: ..."` caption under dashboard title, cached 1h, outside `VIEW_QUERIES`)
- Q5: A (`.github/workflows/weekly_ingest.yml` on `30 20 * * 0` + `workflow_dispatch`, Python `3.12`, running setup → ingest `--pages 5` → skills → views → checks)
- Q6: A (create `docs/README.md` listing screenshots to capture; avoid broken image links)
