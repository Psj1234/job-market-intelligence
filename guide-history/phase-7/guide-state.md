# G.U.I.D.E. State — Phase 7 (v2, Phase 1: Two Sources & Categories)

- **Current phase:** v2, Phase 1 of 7 (project phase 7) — Two-source ingestion (`jsearch` + `freehire`), categories, and cross-source dedupe
- **Current stage:** 7. Finish (Deploy) — complete, committed with `phase 7: categories, job type, freehire source`
- **Next stage:** Phase 8 (v2, Phase 2) when started by the student

## Stages completed
- [x] 1. Start (2026-12-29T07:21:30Z) — Phase 6 notes archived to `guide-history/phase-6/`
- [x] 2. Requirements (Discover) — approved (2026-12-29T07:50:49Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-29T08:12:06Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-29T08:26:44Z)
- [x] 6. Code and test run (Build) — all 10 steps done, `42` tests passing, live migration & `freehire` ingest verified
- [x] 7. Finish (Deploy) — audit entry with two-line retrospective written (2026-12-29T12:22:29Z)

## Decisions recorded
- Q1: A (cap `freehire` at `100` rows per category by default)
- Q2: A (use `cities[0]` fallback `location`; strip HTML tags from `freehire` `description`)
- Q3: A (`normalise_skill(raw)` alias map in `src/transform/skills.py`; insert normalised skills with `ON CONFLICT DO NOTHING`)
- Q4: A (cross-source dedupe by normalised URL or normalised `(title, company, location)`; keep existing row and merge new skills)
- Q5: A (rotate 2 JSearch categories/week via ISO week with `--pages 2`; run `freehire` for all 8 categories weekly)
- Q6: A (add `job_type TEXT` to `sql/001_schema.sql` + idempotent `sql/003_v2_categories.sql` / `scripts/migrate_v2.py`)
