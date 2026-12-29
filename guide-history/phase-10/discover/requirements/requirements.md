# Requirements — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

## Goal
Rank jobs against a signed-in user's skills and resume text, expose job detail and richer search filters, track outbound apply clicks, and report aggregate apply analytics plus an offline `precision@10` evaluation.

## Functional Requirements (each tested once)

- **R1 — `apply_clicks` table & migration:** Add `apply_clicks(id BIGSERIAL PRIMARY KEY, job_id BIGINT NOT NULL REFERENCES raw_jobs(id) ON DELETE CASCADE, user_id BIGINT NULL REFERENCES users(id) ON DELETE SET NULL, clicked_at TIMESTAMPTZ NOT NULL DEFAULT NOW())` to `sql/001_schema.sql`, plus idempotent `sql/006_apply_clicks.sql` and `scripts/migrate_apply_clicks.py`.
  - *Test:* Migration SQL unit test checks required columns, `NULL`, and FK actions; live run applies `migrate_apply_clicks.py` twice cleanly.
- **R2 — Pure-Python matching engine (`src/api/matching.py`):** Compute `match_pct` (`0.0–100.0`) from `0.70 * skill_overlap + 0.30 * tfidf_cosine` (using stdlib `math`/`Counter`/`re`, and `1.00 * tfidf_cosine` when a job has `0` listed skills), returning sorted `matched_skills` and `missing_skills`.
  - *Test:* Unit tests cover full overlap, partial overlap, zero-skill fallback, TF-IDF cosine tie-breaking, and missing/matched skill sets.
- **R3 — `GET /match?category=&location=&job_type=&limit=` (auth):** Loads the user's `user_skills` (plus parsed text from their `resumes` row if still stored, else joined `user_skills`), filters `raw_jobs` optionally by `category`, `location`, and `job_type`, ranks jobs descending by `match_pct`, caps `limit` at `100` (default `20`), and returns job metadata, `match_pct`, `matched_skills`, `missing_skills`, and `apply_url` (`/go/{job_id}`).
  - *Test:* `TestClient` tests cover ranked output, filters, fallback when no resume row exists, and `401` without JWT.
- **R4 — `GET /jobs/{id}` & extended `GET /search` (public):** `GET /jobs/{id}` returns full job detail (including `description`, salary, `category`, `job_type`, `url`, `skills`) or `404`. `GET /search` adds optional `category`, `location`, and `job_type` filters without breaking existing `q`/`city`/`limit` calls.
  - *Test:* `TestClient` tests cover `GET /jobs/{id}` (`200` and `404`) and `/search` filter binding.
- **R5 — `GET /go/{job_id}` (optional auth):** Checks `raw_jobs.url` exists and starts with `http://` or `https://` (`404` otherwise), inserts a row into `apply_clicks` (with `user_id` if a valid Bearer token is sent, else `NULL`), and returns HTTP `302` redirecting to `raw_jobs.url`.
  - *Test:* `TestClient` tests (`follow_redirects=False`) verify `302` `Location`, `apply_clicks` insert with `user_id=None` and with valid JWT, and `404` for missing job or unsafe URL.
- **R6 — `GET /analytics/applies` (public):** Returns aggregate `most_applied_jobs`, `applies_per_category`, and `applies_per_day` with no user emails or IDs.
  - *Test:* `TestClient` test verifies response shape and zero user PII fields; live run verifies counts after clicking `/go/{id}`.
- **R7 — Offline evaluation (`tests/eval_resume_jobs.json` & `scripts/evaluate_matching.py`):** Evaluates 20 hand-labelled India job postings against a sample data-analyst resume and prints `precision@10`.
  - *Test:* Unit test confirms evaluation runs and reports `precision@10` in `[0.0, 1.0]`.

## Guardrails (what must never happen)
1. **No open redirects:** `/go/{job_id}` only redirects to `http://` or `https://` URLs loaded from `raw_jobs`.
2. **No PII in analytics:** `/analytics/applies` returns aggregate counts only (never user emails or `user_id`).
3. **Never break existing routes or require heavy ML deps:** Pure-Python TF-IDF only; keep `/skills`, `/stats`, `/auth/*`, `/profile/*`, and all 59 prior tests passing.
4. **Never log resume text, tokens, or secrets; always use `127.0.0.1`.**
