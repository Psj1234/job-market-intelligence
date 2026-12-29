# Requirement Verification Questions — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

Please fill in `[Answer]:` under each question (e.g. `A`, `B`, or your own note).

## Assumptions I am making
1. Existing `/search?q=&city=&limit=` behaviour stays backwards-compatible; new `category`, `location`, and `job_type` filters are all optional (`location` acts like a broader location filter alongside existing `city`).
2. `GET /match` uses the user's stored `user_skills` plus resume text when an unexpired `resumes` row exists (falling back to joined `user_skills` text after resume expiry/cleanup, so matching still works without raw PDF bytes!).
3. `GET /match` caps `limit` at `100` (default `20`), requires JWT via `Depends(get_current_user)`, and returns `apply_url` pointing to `/go/{job_id}` alongside the job's metadata (`job_id`, `title`, `company`, `location`, `category`, `job_type`, `posted_at`, `match_pct`, `matched_skills`, `missing_skills`).
4. `GET /go/{job_id}` validates the target URL starts with `http://` or `https://` before issuing the `302` redirect (preventing open-redirect / `javascript:` URLs) and returns `404` when the job or URL is missing.
5. `GET /jobs/{id}` is public and returns full job detail (including `description`, `salary_min`, `salary_max`, `category`, `job_type`, `url`, `skills`), or `404` when not found.
6. All tests mock the DB so `pytest` needs no live Postgres, and all local checks use `127.0.0.1:8000` (never `localhost`).

---

## Q1. How should we implement TF-IDF cosine similarity?
- **A (Recommended):** Pure-Python stdlib (`math`, `collections.Counter`, `re`) TF-IDF cosine in `src/api/matching.py`. *(Recommended because it adds zero heavy dependencies, keeps Render's free-tier build fast and memory low, and is easy for a student to read line by line.)*
- **B:** Add `scikit-learn` and use `TfidfVectorizer` + `cosine_similarity`.
- **C:** Simple Jaccard word overlap instead of TF-IDF cosine.
- **D:** External embeddings API.
- **Other (please describe):**

[Answer]: A

---

## Q2. How should skill overlap and TF-IDF cosine be weighted into the 0–100 match %?
- **A (Recommended):** `0.70 * skill_overlap + 0.30 * text_similarity` (scaled to `0–100`, rounded to 1 decimal). When a job has `0` listed skills, use `text_similarity` alone (`1.00 * text_similarity`) so valid roles aren't forced to a low cap. *(Recommended because concrete skill matches matter most to job seekers while text similarity breaks ties and rewards relevant descriptions.)*
- **B:** `0.50 * skill_overlap + 0.50 * text_similarity`.
- **C:** `0.80 * skill_overlap + 0.20 * text_similarity`.
- **D:** Skill overlap only (ignore text similarity when skills exist).
- **Other (please describe):**

[Answer]: A

---

## Q3. Should `GET /go/{job_id}` optionally capture `user_id` if a valid Bearer token is sent?
- **A (Recommended):** Yes — use an optional Bearer token dependency so logged-in API calls record `user_id`, while unauthenticated browser clicks still succeed (`user_id = NULL`) and `302`-redirect immediately. *(Recommended because plain `<a href="/go/123">` browser clicks don't attach custom headers, yet signed-in requests still get user attribution.)*
- **B:** Always store `user_id = NULL` (ignore Authorization header).
- **C:** Require authentication (`401` if no token is sent).
- **D:** Pass `user_id` as a query parameter `?user_id=...`.
- **Other (please describe):**

[Answer]: A

---

## Q4. Should `GET /analytics/applies` be public or require authentication?
- **A (Recommended):** Public read-only aggregate endpoint (matching `/skills` and `/stats`), returning only counts (`most_applied_jobs`, `applies_per_category`, `applies_per_day`) with no user emails or IDs. *(Recommended because dashboards and public portfolio demos can read aggregate click counts directly without leaking personal data.)*
- **B:** Require JWT authentication (`Depends(get_current_user)`).
- **C:** Require an admin flag on the `users` table (not yet built).
- **D:** Expose only `applies_per_category` publicly.
- **Other (please describe):**

[Answer]: A

---

## Q5. How should we build the hand-labelled evaluation for `precision@10`?
- **A (Recommended):** Commit a small, reproducible hand-labelled dataset (`tests/eval_resume_jobs.json`, e.g. 20 realistic India job postings across categories labelled relevant `1` or not `0` for a data-analyst resume) plus `scripts/evaluate_matching.py` that computes and prints `precision@10` (and is checked in `pytest`). *(Recommended because it gives an honest, repeatable offline benchmark that never depends on shifting live API postings.)*
- **B:** Query the live database, print top 10, and label them manually inside `test-report.md` only.
- **C:** Generate random synthetic labels.
- **D:** Skip the script and compute `precision@10` by hand in chat.
- **Other (please describe):**

[Answer]: A

---

## Q6. How should we create the `apply_clicks` table in Postgres?
- **A (Recommended):** Add `CREATE TABLE IF NOT EXISTS apply_clicks (...)` (with `user_id BIGINT NULL REFERENCES users(id) ON DELETE SET NULL`, `job_id BIGINT NOT NULL REFERENCES raw_jobs(id) ON DELETE CASCADE`, `clicked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`) to `sql/001_schema.sql` **and** add idempotent `sql/006_apply_clicks.sql` + `scripts/migrate_apply_clicks.py`. *(Recommended because it matches the migration pattern from Phases 7–9 and keeps historical click analytics intact even if a user deletes their account.)*
- **B:** Add `apply_clicks` to `sql/001_schema.sql` only and re-run `scripts/setup_db.py`.
- **C:** Create `sql/006_apply_clicks.sql` only and apply manually in SQL Editor.
- **D:** Introduce Alembic migrations now.
- **Other (please describe):**

[Answer]: A
