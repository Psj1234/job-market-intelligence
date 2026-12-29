# Requirement Verification Questions — Phase 7 (v2, Phase 1: Two Sources & Categories)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). These questions use our real checks from Start (`408` `jsearch` rows in Postgres, and a live `freehire.me` sample showing `meta.total = 202,711`, HTML descriptions, `cities` arrays, redirect `apply_url` links, and `skills` slugs like `powerbi` / `google-sheets`). Nothing will be written until you answer and approve the plans.

---

## Questions

### Q1. How many rows should `freehire` fetch per category?
`freehire.me` has `meta.total = 202,711` jobs in India and requires no API key, so we need a clean limit per category to keep runs fast and respectful.

- **A. (Recommended)** Cap at **`100` rows per category** (`limit=100`, default `--limit-per-category 100`) across all 8 categories (~`800` postings total per run). *Why:* Fast single-page fetch per category, rich multi-category coverage, and gentle on freehire's free API.
- **B.** Cap at `200` rows per category (2 pages per category, ~`1,600` postings).
- **C.** Cap at `50` rows per category (smaller, faster test dataset).
- **D.** Cap at `500` rows per category (heavier DB and slower weekly run).
- **Other (please describe):**

[Answer]: A

---

### Q2. How should we clean `freehire`'s `location` and HTML `description`?
In our live sample, `freehire` returned `"location": "Bengaluru, Karnataka, India"`, `"cities": ["Bengaluru"]`, and HTML tags (`<p>`, `<ul>`, `<li>`) in `description`. Meanwhile JSearch stores `"Bengaluru"`.

- **A. (Recommended)** Use `cities[0]` when present (falling back to `location`) and strip HTML tags from `description` cleanly (using stdlib `html.unescape` + regex). *Why:* Aligns city names directly with JSearch (`"Bengaluru"`) for charts and cross-source dedupe, and keeps `/search` results and regex skills free of HTML noise.
- **B.** Keep the full `"location"` string (`"Bengaluru, Karnataka, India"`) and strip HTML tags.
- **C.** Use `cities[0]` and keep raw HTML in `description`.
- **D.** Store both raw `location` and raw HTML unchanged.
- **Other (please describe):**

[Answer]: A

---

### Q3. How should we normalise `freehire`'s `skills` list into `job_skills`?
`freehire` returns slugs such as `"powerbi"`, `"google-sheets"`, `"data-quality"`, `"pandas"`, `"python"`, `"sql"`, and `"tableau"`.

- **A. (Recommended)** Add a `normalise_skill(raw)` helper in `src/transform/skills.py` with an explicit alias map (`powerbi` → `power bi`, `sklearn` → `scikit-learn`, `data-visualization` / `data-visualisation` → `data visualisation`, `ab-testing` / `a-b-testing` → `a/b testing`, etc.), otherwise lowercase and replace `-`/`_` with spaces; insert into `job_skills` with `ON CONFLICT DO NOTHING`. *Why:* Keeps shared skills merged cleanly with JSearch's vocabulary while preserving new non-data category skills (like `seo`, `crm`, `react`).
- **B.** Insert only skills that match our existing 24 data-role skills (drops skills from software/marketing/finance/HR).
- **C.** Store raw `freehire` slugs without normalising (`powerbi`, `data-analytics`).
- **D.** Normalise with aliases and drop any skill shorter than 2 characters except `r`.
- **Other (please describe):**

[Answer]: A

---

### Q4. How should cross-source deduplication pick the winning row when JSearch and freehire return the same posting?
`freehire` uses redirect `apply_url` links (`freehire.me/api/v1/go/...`), so matching often relies on normalised `(title, company, location)` (lowercase, collapsed whitespace, trimmed punctuation).

- **A. (Recommended)** Match on normalised URL when non-empty and identical (ignoring trailing slash/query params on non-redirect links), otherwise on normalised `(title, company, location)`. When a duplicate matches an existing row, keep the existing row (preserving JSearch salary data) and **merge any new skills** into its `job_skills`. *Why:* Guarantees zero duplicate `(title, company, location)` pairs across sources without losing salaries or skills from either source.
- **B.** Always overwrite with `freehire` (risks clearing salary data from JSearch).
- **C.** Skip duplicates without merging skills from the second source.
- **D.** Keep both rows when only `(title, company, location)` matches (would fail success criterion 3).
- **Other (please describe):**

[Answer]: A

---

### Q5. How should `weekly_ingest.yml` rotate JSearch categories within 200 credits/month?
We have **8 categories** (`data_analytics`, `software_engineering`, `marketing`, `sales`, `finance`, `hr`, `design`, `operations`). With 2–4 keywords per category, 1 page per keyword = 1 credit.

- **A. (Recommended)** Rotate **2 categories per week** using the ISO week number (`(iso_week % 4) * 2`) with `--pages 2` on JSearch (`2` categories × ~`2–3` keywords × `2` pages ≈ `8–12` credits/week ≈ **`~40–48` credits/month**, covering all 8 categories every 4 weeks), while running `freehire` for **all 8 categories** every week (0 credits). *Why:* Keeps JSearch safely under 200 credits/month even with occasional manual re-runs.
- **B.** Rotate **1 category per week** with `--pages 5` (~`20` credits/week ≈ `~80`/month; covers all 8 categories every 8 weeks).
- **C.** Rotate **2 categories per week** with `--pages 5` (~`40` credits/week ≈ `~160`/month; leaves very little margin for manual runs).
- **D.** Rotate **2 categories per week** using `--pages 1` (~`8` credits/week ≈ `~32`/month).
- **Other (please describe):**

[Answer]: A

---

### Q6. How should we migrate and backfill `raw_jobs` (`category` → `job_type`) safely?
Right now `raw_jobs` has `408` rows whose `category` column holds employment types (`Full–time`, `Contractor`, `Internship`, `Part-time`, `Full–time and Internship`), and there is no `job_type` column yet.

- **A. (Recommended)** Add `job_type TEXT` to `sql/001_schema.sql` (for fresh DBs) AND create an idempotent migration `sql/003_v2_categories.sql` + `scripts/migrate_v2.py` that adds `job_type TEXT IF NOT EXISTS`, copies `category` → `job_type` only where `job_type IS NULL` and `category` is an employment type (`Full–time`, `FULLTIME`, `Contractor`, `Internship`, `Part-time`, `Full–time and Internship`, etc.), then sets those rows' `category = 'data_analytics'`. *Why:* Safe to run twice — never overwrites real categories like `'marketing'` with `'job_type'`, and keeps existing API, dashboard, and views working.
- **B.** Put the `ALTER TABLE` and `UPDATE` directly inside `sql/001_schema.sql`.
- **C.** Backfill all existing rows blindly (`UPDATE raw_jobs SET job_type = category, category = 'data_analytics'` without a `WHERE` guard — unsafe if run twice!).
- **D.** Create a new table `raw_jobs_v2` (breaks existing views, API, and dashboard).
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 6 notes archived:** Phase 6's `guide-docs/` has been moved untouched into `guide-history/phase-6/`, and Phase 7 uses a fresh `guide-docs/`.
2. **Existing API, dashboard & views preserved:** `v_top_skills`, `v_salary_by_category`, `src/app/dashboard.py`, `src/api/main.py`, and all 35 existing `pytest` tests stay working with zero breaking changes.
3. **8-category map in `src/ingest/categories.py`:** Defines `CATEGORIES` with `data_analytics`, `software_engineering`, `marketing`, `sales`, `finance`, `hr`, `design`, and `operations` (plus the weekly rotation helper).
4. **Intra-run & cross-source dedupe:** Cross-source dedupe normalises URL (ignoring query/fragment/trailing slash) or `(title, company, location)` (lowercase, collapsed whitespace, stripped punctuation) so both SQL check and live ingest find `0` duplicate `(title, company, location)` pairs across sources.
5. **`freehire` licence note in `README.md`:** We will add a clear note that `freehire`'s free tier is for personal / non-commercial use.
6. **Secrets & loopback:** Never open, print, search, or commit `.env` or `.env.local`; use `127.0.0.1` (never `localhost`).
7. **Strict Phase 7 scope:** No new dashboard pages, API endpoints, or semantic embeddings yet (those belong to later v2 phases).
