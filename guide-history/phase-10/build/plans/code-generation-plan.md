# Code Generation Plan — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Migration, matching engine, endpoints & offline evaluation (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_matching_and_tracking.py` testing:
  - Pure-Python TF-IDF cosine similarity & `score_job_match()` (full overlap, partial overlap, zero-skill fallback, TF-IDF tie-breaking, sorted `matched_skills` / `missing_skills`)
  - `GET /match` (ranked output, `apply_url` `/go/{job_id}`, optional `category`/`location`/`job_type`/`limit` filters, fallback when no `resumes` row exists, `401` without JWT)
  - `GET /jobs/{id}` (`200` job detail and `404` when missing)
  - Extended `GET /search` (`category`, `location`, `job_type` filters bound cleanly; backwards-compatible with `q`/`city`/`limit`)
  - `GET /go/{job_id}` (`302` redirect with `follow_redirects=False`, inserts into `apply_clicks` with `user_id=None` or valid JWT `user_id`, `404` for missing job or unsafe non-`http(s)` URL)
  - `GET /analytics/applies` (`most_applied_jobs`, `applies_per_category`, `applies_per_day`, zero user PII)
  - `sql/006_apply_clicks.sql` schema assertions
  - `scripts/evaluate_matching.py` computes `precision@10` on `tests/eval_resume_jobs.json`
  Run `.\.venv\Scripts\pytest.exe` and quote the real failing output.
- [x] **Step 2:** Add `apply_clicks` to `sql/001_schema.sql`; create idempotent `sql/006_apply_clicks.sql` and `scripts/migrate_apply_clicks.py`.
- [x] **Step 3:** Add `get_optional_current_user` to `src/api/auth.py` (never raises `401` if Bearer token is absent or invalid).
- [x] **Step 4:** Create `src/api/matching.py` with pure-Python TF-IDF cosine similarity, `score_job_match()`, `rank_jobs()`, Pydantic models, and SQL constants.
- [x] **Step 5:** Update `src/api/main.py` adding `GET /match`, `GET /jobs/{job_id}`, optional `category`/`location`/`job_type` filters on `GET /search`, `GET /go/{job_id}`, and `GET /analytics/applies`.
- [x] **Step 6:** Create hand-labelled `tests/eval_resume_jobs.json` (20 postings) and `scripts/evaluate_matching.py` computing and printing `precision@10`.
- [x] **Step 7 (TDD — Green):** Run bare `.\.venv\Scripts\pytest.exe -v` and confirm all tests pass (Phase 0–9 test files untouched).

## Unit 2: Live migration, evaluation, end-to-end verification & test report
- [x] **Step 8:** Run `.\.venv\Scripts\python.exe scripts/migrate_apply_clicks.py` **twice** against Postgres to verify idempotency.
- [x] **Step 9:** Run `.\.venv\Scripts\python.exe scripts/evaluate_matching.py` to capture the real `precision@10` evaluation score.
- [x] **Step 10:** Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command and verify `/match`, `/jobs/{id}`, extended `/search`, `/go/{job_id}` (`302` + `apply_clicks` DB row), and `/analytics/applies`, check `localhost` grep is empty, and write `guide-docs/build/test-report.md` quoting every real output.

## Success criteria mapped to steps
1. `/match` returns ranked jobs with match % and missing skills → **Step 7, Step 10**
2. `/go/{id}` logs a row in `apply_clicks` and returns a 302 to the job url → **Step 7, Step 10**
3. `/analytics/applies` shows most-applied jobs and per-category counts → **Step 7, Step 10**
4. Evaluation number is in the test report, and `pytest` passes → **Step 7, Step 9, Step 10**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 7, Step 10**
