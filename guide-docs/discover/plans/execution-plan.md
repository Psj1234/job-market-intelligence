# Execution Plan — Phase 7 (v2, Phase 1: Two Sources & Categories)

This plan splits Phase 7 into two units of work, built test-first (TDD) and verified with bare `pytest` plus live Postgres queries.

## Unit 1: Schema migration, categories, skill normalisation, `freehire` client & dedupe (TDD)
1. **Test first (red): create `tests/test_freehire_and_categories.py`** — test:
   - `CATEGORIES` contains all 8 required categories (including `data_analytics` with the 4 original keywords)
   - `get_weekly_jsearch_categories(iso_week)` returns 2 categories per week and rotates through all 8 across 4 weeks
   - `normalise_skill(raw)` normalises `powerbi` → `power bi`, `sklearn` → `scikit-learn`, `data-visualization`/`data-visualisation` → `data visualisation`, `data-analytics` → `data analytics`, `a-b-testing` → `a/b testing`, `google-sheets` → `google sheets`
   - `freehire.normalise_freehire(job)` maps `public_slug` → `source_job_id`, `cities[0]` fallback `location`, strips HTML from `description`, maps `category`, `posted_at`, `apply_url` → `url`, sets `source="freehire"`, and returns normalised `skills`
   - `freehire.fetch_freehire_jobs(query, limit)` pages with `offset` until reaching `limit` or `meta.total`
   - `dedupe.dedupe_key_url(url)` ignores query/fragment/trailing slash and skips `freehire.me/api/v1/go/` redirect URLs; `dedupe.dedupe_key_tcl(title, company, location)` normalises case/whitespace/punctuation
   - `sql/003_v2_categories.sql` adds `job_type TEXT` and safely guards the backfill `UPDATE`
   - `.github/workflows/weekly_ingest.yml` runs `migrate_v2.py`, `freehire`, rotated `jsearch`, `run_skills`, `run_views.py`, `check_data.py`
   Run bare `pytest` and quote the failing output.
2. **Add `src/ingest/categories.py`** — 8-category dict + `get_weekly_jsearch_categories(iso_week)`.
3. **Update `src/transform/skills.py`** — add `SKILL_ALIASES` and `normalise_skill(raw)` (keeping all 24 regex patterns and existing tests intact).
4. **Add `src/ingest/dedupe.py`** — pure helpers for normalised URL / `(title, company, location)` dedupe keys, plus DB lookup helper so cross-source duplicates keep the existing row and merge skills.
5. **Add `src/ingest/freehire.py`** — `fetch_freehire_jobs()`, `strip_html()`, `normalise_freehire()`, and `run_freehire_ingest()` (batched upserts + cross-source dedupe + skill merge + `ingest_runs` logging).
6. **Update `sql/001_schema.sql`, add `sql/003_v2_categories.sql` & `scripts/migrate_v2.py`** — idempotent migration adding `job_type TEXT` and guarded backfill (`category` → `job_type`, then `category = 'data_analytics'`).
7. **Update `src/ingest/run_ingest.py`** — accept optional `--categories` / `--rotate-weekly`, keep `jsearch.normalise(job)`'s default output dict intact so `tests/test_jsearch.py` stays untouched and passing, set `category` from query group and `job_type` from `job_employment_type`, and apply cross-source dedupe.

## Unit 2: Workflow, README, live migration & verification
8. **Update `.github/workflows/weekly_ingest.yml` and `README.md`** — run `migrate_v2.py`, `freehire` for all 8 categories (0 credits), rotated JSearch (2 categories × `--pages 2`), then skills/views/checks. Add `freehire`'s personal / non-commercial free-tier note in `README.md`.
9. **Run live migration, `freehire` ingest & checks** — run `scripts/migrate_v2.py` twice (confirm idempotency & no `FULLTIME` / employment types in `category`), run `python -m src.ingest.freehire --limit-per-category 100` across all 8 categories (0 RapidAPI credits!), run SQL checks for `source` counts, `DISTINCT category` count, and `0` duplicate `(title, company, location)` pairs across sources, and run bare `pytest`.

## Tests to write and run
- `tests/test_freehire_and_categories.py` (TDD: red before code, green after).
- Existing 35 v1 tests (untouched), run via bare `pytest`.
- Live Postgres checks: `migrate_v2.py` twice, `freehire` ingest across all 8 categories, `source`/`category` counts, cross-source duplicate SQL check.

## What we will not do
- Will not break existing API, dashboard, SQL views, or any of the 35 v1 tests.
- Will not spend unnecessary JSearch credits during Phase 7 build/verification (`freehire` is free).
- Will not open, print, search, or commit `.env` or `.env.local`.
- Will not use `localhost` anywhere (only `127.0.0.1`).
