# G.U.I.D.E. State — Phase 1 (JSearch Ingestion)

- **Current phase:** Phase 1 of 7 — JSearch ingestion pipeline
- **Current stage:** 7. Finish (Deploy) — complete; files staged, key check passed, awaiting commit request and message
- **Next stage:** Commit Phase 1 (only when student asks, with their message), then begin Phase 2 (Skill enrichment)

## Stages completed
- [x] 1. Start (2026-12-25T18:51:46Z) — Phase 0 notes archived to `guide-history/phase-0/`
- [x] 2. Requirements (Discover) — approved (2026-12-25T18:59:17Z)
- [x] 3. User stories — skipped (not requested for Phase 1)
- [x] 4. Execution plan (Discover) — approved (2026-12-25T18:59:53Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-25T19:00:34Z)
- [x] 6. Code and test run (Build) — Steps 1–10 complete, including TDD `stable_job_id()` deduplication fix and live verification (`233` unique rows, `0` duplicate IDs, `0` duplicate URLs)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; key check run on staged files (2026-12-25T19:23:18Z)

## Decisions recorded
- Q1: A (count `num_pages` credits per successful `fetch_page()` call; print total)
- Q2: A (`RAPIDAPI_KEY = None` when unset in `config.py`; raise `ValueError` in `fetch_page()`)
- Q3: A (wait 2s and retry once on HTTP 429/5xx; raise `RuntimeError` with status code only)
- Q4: A (`ON CONFLICT (source, source_job_id) DO UPDATE SET` refreshing fields and `fetched_at = NOW()`)
- Q5: A (skip jobs with missing/blank `job_id` and print skipped count)
- Q6: A (minimal CLI with `--pages` 1–20 default 5; `date_posted="all"` default on `fetch_page()`)
- Rotating JSearch v2 `job_id` fix: extract stable 24-char decoded prefix before `:` so `ON CONFLICT` deduplicates across API calls (`366 → 213`, then Run 3 verified `0` duplicate IDs and `0` duplicate URLs)
