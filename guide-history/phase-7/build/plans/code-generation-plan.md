# Code Generation Plan — Phase 7 (v2, Phase 1: Two Sources & Categories)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Migration, categories, skill normalisation, dedupe & `freehire` client (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_freehire_and_categories.py` testing:
  - `CATEGORIES` has all 8 required categories (with `data_analytics` keeping the 4 original keywords)
  - `get_weekly_jsearch_categories(iso_week)` returns 2 categories per week and covers all 8 across 4 weeks
  - `normalise_skill(raw)` normalises aliases (`powerbi` → `power bi`, `data-analytics` → `data analytics`, `data-visualization` → `data visualisation`, `sklearn` → `scikit-learn`, `a-b-testing` → `a/b testing`, `google-sheets` → `google sheets`)
  - `freehire.normalise_freehire(job)` maps `public_slug` → `source_job_id`, `cities[0]` fallback `location`, strips HTML from `description`, maps `category`, `posted_at`, `apply_url` → `url`, sets `source="freehire"`, and normalises `skills`
  - `freehire.fetch_freehire_jobs(query, limit)` pages via `offset` until reaching `limit` or `meta.total`
  - `dedupe.dedupe_key_url()` ignores query/fragment/trailing slash and skips `freehire.me/api/v1/go/` redirect URLs; `dedupe.dedupe_key_tcl()` normalises case/whitespace/punctuation
  - `sql/003_v2_categories.sql` adds `job_type TEXT` and guards the backfill `UPDATE`
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 2:** Create `src/ingest/categories.py` with the 8-category map and `get_weekly_jsearch_categories(iso_week)`.
- [x] **Step 3:** Update `src/transform/skills.py` adding `SKILL_ALIASES` and `normalise_skill(raw)` (all 24 regex patterns untouched).
- [x] **Step 4:** Create `src/ingest/dedupe.py` with pure URL / `(title, company, location)` key helpers and a batch-friendly existing-index lookup helper.
- [x] **Step 5:** Create `src/ingest/freehire.py` implementing `strip_html()`, `fetch_freehire_jobs()`, `normalise_freehire()`, and CLI `run_freehire_ingest(limit_per_category=100)` with cross-source dedupe, skill merge, batched upserts, and `ingest_runs` logging.
- [x] **Step 6:** Update `sql/001_schema.sql` (`job_type TEXT`), create `sql/003_v2_categories.sql` and `scripts/migrate_v2.py` (idempotent, guarded backfill).
- [x] **Step 7:** Update `src/ingest/run_ingest.py` to support `--rotate-weekly` and `--categories`, set `category` from query group and `job_type` from `job_employment_type`, apply cross-source dedupe, and keep `jsearch.normalise()` backwards-compatible so `tests/test_jsearch.py` stays untouched.
- [x] **Step 8 (TDD — Green):** Run `.\.venv\Scripts\pytest.exe -v` (confirm all tests pass, including untouched Phase 0–6 tests).

## Unit 2: Workflow, README, live migration & verification
- [x] **Step 9:** Update `.github/workflows/weekly_ingest.yml` (`migrate_v2.py`, `freehire` for all 8 categories, rotated JSearch 2 categories × `--pages 2`, then skills/views/checks) and add `freehire`'s personal / non-commercial free-tier note to `README.md`.
- [x] **Step 10:** Run `scripts/migrate_v2.py` **twice** against live Postgres (confirm idempotency & no employment types in `category`), run `python -m src.ingest.freehire --limit-per-category 100` (0 JSearch credits!), verify `source` counts, `COUNT(DISTINCT category)`, cross-source duplicate `(title, company, location)` check (`0`), re-run `scripts/run_views.py` and `scripts/check_data.py`, and write `guide-docs/build/test-report.md` quoting every real output.

## Success criteria mapped to steps
1. `freehire` runs for ≥ 2 categories; `SELECT source, COUNT(*) FROM raw_jobs GROUP BY 1` shows both `jsearch` and `freehire` → **Step 10**
2. `SELECT COUNT(DISTINCT category) FROM raw_jobs` ≥ 2; old rows have `job_type` set and no `FULLTIME` in `category` → **Step 10**
3. Duplicate check finds `0` duplicate `(title, company, location)` pairs across sources → **Step 10**
4. `pytest` passes → **Step 8**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 8, Step 10**
