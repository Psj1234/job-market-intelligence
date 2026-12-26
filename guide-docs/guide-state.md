# G.U.I.D.E. State — Phase 2 (Skill Enrichment)

- **Current phase:** Phase 2 of 7 — Skill enrichment into `job_skills`
- **Current stage:** 7. Finish (Deploy) — complete; files staged, key check passed, awaiting commit request and message
- **Next stage:** Commit Phase 2 (only when student asks, with their message), then begin Phase 3 (Analytics SQL)

## Stages completed
- [x] 1. Start (2026-12-25T19:45:21Z) — Phase 1 notes archived to `guide-history/phase-1/`
- [x] 2. Requirements (Discover) — approved (2026-12-25T20:04:16Z)
- [x] 3. User stories — skipped (not requested for Phase 2)
- [x] 4. Execution plan (Discover) — approved (2026-12-25T20:07:09Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-25T20:08:09Z)
- [x] 6. Code and test run (Build) — Steps 1–7 complete (`811` skill rows inserted, Run 2 `0` newly inserted, `11 passed in 0.57s`)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; key check run on staged files (2026-12-26T05:00:59Z)

## Decisions recorded
- Q1: A (allow minor US/UK & hyphen variants inside each single regex; store exact canonical names)
- Q2: A (case-insensitive `\b...\b` for 23 skills; case-sensitive `(?<![A-Za-z0-9&])R(?![A-Za-z0-9&])` for `r`)
- Q3: A (coverage report prints `title_only_skill_pairs / total_skill_pairs` as counts and percentage)
- Q4: A (count newly inserted rows via `ON CONFLICT DO NOTHING RETURNING job_id`, plus total pairs extracted)
- Q5: A (treat `None` as `""`, scan `title` and `description` separately, include all jobs in denominator)
