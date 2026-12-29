# Execution Plan — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

## Unit 1: Migration, matching engine, endpoints & offline evaluation (TDD)
Files to add or change, in order:
1. **`tests/test_matching_and_tracking.py`** (new, written first for TDD Red):
   - Scoring unit tests: full skill overlap, partial overlap, zero-skill fallback to TF-IDF cosine, TF-IDF tie-breaking, sorted `matched_skills` / `missing_skills`.
   - `GET /match`: ranked results with `match_pct`, `matched_skills`, `missing_skills`, `apply_url` (`/go/{job_id}`), filters (`category`, `location`, `job_type`, `limit`), fallback when no `resumes` row exists, `401` without JWT.
   - `GET /jobs/{id}`: full job detail (`200`) and missing job (`404`).
   - Extended `GET /search`: optional `category`, `location`, `job_type` filters bound cleanly without breaking existing `q`/`city`/`limit`.
   - `GET /go/{job_id}`: `follow_redirects=False` returns `302` `Location`, inserts into `apply_clicks` (`user_id=None` when anonymous, `user_id` when valid Bearer token sent), returns `404` for missing job or non-`http(s)` URL.
   - `GET /analytics/applies`: returns `most_applied_jobs`, `applies_per_category`, `applies_per_day` with no user PII.
   - Migration check for `sql/006_apply_clicks.sql`.
   - Offline evaluation check calling `scripts/evaluate_matching.py` on `tests/eval_resume_jobs.json`.
2. **`sql/001_schema.sql`**, **`sql/006_apply_clicks.sql`** (new), **`scripts/migrate_apply_clicks.py`** (new): idempotent `apply_clicks` table.
3. **`src/api/auth.py`**: add `get_optional_current_user` (returns `UserOut | None`, never raises `401` when header is absent/invalid).
4. **`src/api/matching.py`** (new): pure-Python tokeniser, IDF computation, TF-IDF cosine similarity, `score_job_match()`, `rank_jobs()`, Pydantic response models (`MatchedJob`, `JobDetail`, `ApplyAnalytics`, etc.), and SQL queries for `/match`, `/jobs/{id}`, `/go/{job_id}`, and `/analytics/applies`.
5. **`src/api/main.py`**: wire `GET /match`, `GET /jobs/{job_id}`, extended `GET /search` filters (`category`, `location`, `job_type`), `GET /go/{job_id}`, and `GET /analytics/applies`. Keep `/skills`, `/stats`, `/auth/*`, `/profile/*` untouched.
6. **`tests/eval_resume_jobs.json`** (new) & **`scripts/evaluate_matching.py`** (new): 20 hand-labelled India job postings against a sample data-analyst resume, computing and printing `precision@10`.

## Unit 2: Live migration, end-to-end verification, evaluation & test report
1. Run `.\.venv\Scripts\python.exe scripts/migrate_apply_clicks.py` twice against Postgres to verify idempotency.
2. Run `.\.venv\Scripts\python.exe scripts/evaluate_matching.py` and capture the real `precision@10` result.
3. Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command and verify:
   - `GET /match` with a temporary signed-in user + skills (show ranked jobs with `match_pct`, `matched_skills`, `missing_skills`, `apply_url`)
   - `GET /jobs/{id}` (`200`) and `GET /search?q=analyst&category=data_analytics&location=Bengaluru` (`200`)
   - `GET /go/{job_id}` (`302` redirect to `raw_jobs.url`) + DB query confirming row inserted in `apply_clicks`
   - `GET /analytics/applies` (`200`, showing `most_applied_jobs`, `applies_per_category`, `applies_per_day`)
   - Clean up the temporary smoke-test user and stop the server cleanly. (Leave the smoke `apply_clicks` row or report its exact cleanup — let's remove the synthetic smoke user/clicks in `finally:` *after* printing the live query + `/analytics/applies` output, so analytics stay clean.)
4. Run bare `.\.venv\Scripts\pytest.exe -v`, check for `localhost`, and write `guide-docs/build/test-report.md` quoting every real output (red, green, eval, live API & DB outputs).

## What we will NOT do
- Do not add `scikit-learn` or other heavy ML libraries.
- Do not touch existing Phase 0–9 test files (`tests/test_api.py`, etc.).
- Do not build Streamlit v2 pages, email alerts, or resume OCR (later phases).
- Do not log resume text, tokens, passwords, or secrets; never use `localhost`.
