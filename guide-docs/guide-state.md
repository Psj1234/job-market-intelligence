# G.U.I.D.E. State — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

- **Current phase:** v2, Phase 4 of 7 (project phase 10) — Skill-overlap + TF-IDF matching engine, `/match`, `/jobs/{id}`, extended `/search` filters, `/go/{job_id}` tracking redirect, `/analytics/applies`, and precision@10 evaluation
- **Current stage:** 7. Finish (Deploy) — complete, committed with `phase 10: matching engine and apply-click tracking`
- **Next stage:** Phase 11 (v2, Phase 5) when started by the student

## Stages completed
- [x] 1. Start (2026-12-29T17:56:17Z) — repo checked at `5696b83`, Phase 9 archived to `guide-history/phase-9/`
- [x] 2. Requirements (Discover) — approved (2026-12-29T18:18:49Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-29T18:19:27Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-29T18:22:07Z)
- [x] 6. Code and test run (Build) — all 10 steps done, `66` tests passing, `Precision@10: 1.00`, live `/match` + `/go` + `/analytics` verified
- [x] 7. Finish (Deploy) — audit entry with two-line retrospective written (2026-12-29T18:42:03Z)

## Decisions recorded
- Q1: A (pure-Python stdlib TF-IDF cosine)
- Q2: A (`0.70 * skill_overlap + 0.30 * tfidf_cosine`, `1.00 * tfidf_cosine` when job has `0` skills)
- Q3: A (optional Bearer token on `GET /go/{job_id}`: records `user_id` if valid, else `NULL`)
- Q4: A (`GET /analytics/applies` is public read-only aggregates)
- Q5: A (committed `tests/eval_resume_jobs.json` + `scripts/evaluate_matching.py` reporting `precision@10`)
- Q6: A (`sql/001_schema.sql` + `sql/006_apply_clicks.sql` + `scripts/migrate_apply_clicks.py`)
