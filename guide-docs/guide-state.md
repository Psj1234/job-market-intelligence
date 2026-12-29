# G.U.I.D.E. State — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

- **Current phase:** v2, Phase 3 of 7 (project phase 9) — Resume upload (PDF parsing + skill extraction), 10/30-day retention, and daily cleanup workflow
- **Current stage:** 7. Finish (Deploy) — complete, committed with `phase 9: resume upload, retention and cleanup`
- **Next stage:** Phase 10 (v2, Phase 4) when started by the student

## Stages completed
- [x] 1. Start (2026-12-29T16:15:38Z) — repo checked at `3946785`, Phase 8 archived to `guide-history/phase-8/`
- [x] 2. Requirements (Discover) — approved (2026-12-29T16:51:08Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-29T16:52:14Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-29T16:53:36Z)
- [x] 6. Code and test run (Build) — all 10 steps done, `59` tests passing, live migration & upload/re-upload/cleanup/delete verified
- [x] 7. Finish (Deploy) — audit entry with two-line retrospective written (2026-12-29T17:47:39Z)

## Decisions recorded
- Q1: A (extension/content-type + `%PDF-` magic bytes + `<= 5 MB` + `pypdf` error check)
- Q2: A (replace `user_skills` transactionally on re-upload)
- Q3: A + blank-text message (`200`, `skills_count: 0`, `"No text found — it may be a scanned PDF."` when text is blank)
- Q4: A (`scripts/cleanup_resumes.py` + `cleanup_resumes.yml` daily at `21:30 UTC` / `03:00 IST`)
- Q5: A (`404 Not Found` from `GET /profile/resume` when no resume is on file)
- Q6: A (add tables to `sql/001_schema.sql` + `sql/005_resumes.sql` + `scripts/migrate_resumes.py`)
