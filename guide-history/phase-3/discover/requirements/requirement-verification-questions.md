# Requirement Verification Questions — Phase 3 (Analytics SQL & Data Checks)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). These questions use the real `raw_jobs` counts we inspected during Start (`233` postings, `18` with salary, `205` with `posted_at` across `28` distinct weeks, `4` categories). Nothing will be written until you answer and approve the plans.

---

## Questions

### Q1. What denominator should `share_pct` use in `v_top_skills(skill, postings, share_pct)`?
For example, `sql` appears in `116` postings, `233` total postings exist in `raw_jobs`, `184` postings have at least one matched skill, and `811` total `(job_id, skill)` rows exist.

- **A. (Recommended)** Share of **all** postings in `raw_jobs` (`116 / 233 = 49.8%`), rounded to 1 decimal place. *Why:* It answers "what percent of job postings ask for this skill?" clearly and honestly.
- **B.** Share of postings that matched at least one skill (`116 / 184 = 63.0%`).
- **C.** Share of total `job_skills` rows (`116 / 811 = 14.3%`, so all rows sum to 100%).
- **D.** Share of all postings in `raw_jobs`, rounded to 2 decimal places.
- **Other (please describe):**

[Answer]: A

---

### Q2. How should `v_top_skills_by_city(city, skill, postings)` handle `India` (42 rows) and `Anywhere` (7 rows)?
Because JSearch puts `job_location` into `location` when `job_city` is missing, values include actual cities (`Bengaluru`, `Hyderabad`, `Gurugram`) plus broader values (`India`, `Anywhere`).

- **A. (Recommended)** Use `raw_jobs.location` directly as `city` (excluding only `NULL` or blank strings). *Why:* Keeps every job in the view without silently hiding remote or country-wide postings; the dashboard in Phase 4 can filter or highlight them.
- **B.** Exclude `'India'` and `'Anywhere'` so only specific city names appear.
- **C.** Relabel `'India'` and `'Anywhere'` as `'Unspecified / Remote'`.
- **D.** Keep only the top 10 locations by posting count.
- **Other (please describe):**

[Answer]: A

---

### Q3. How should `v_postings_weekly` and `v_skill_trend_weekly` handle the 28 postings with `NULL` `posted_at`?
A **week bucket** uses PostgreSQL's `date_trunc('week', posted_at)::date` (Monday start date of that week). Real `posted_at` dates span `2012-07-27` to `2026-12-25` across `28` distinct weeks.

- **A. (Recommended)** Include only rows `WHERE posted_at IS NOT NULL`, grouped by `date_trunc('week', posted_at)::date AS week` and ordered ascending. *Why:* Keeps every `week` bucket a real date with no `NULL` bucket, so trend charts and ordering checks stay clean.
- **B.** Fall back to `COALESCE(posted_at, fetched_at)` when `posted_at` is `NULL` (risks putting old jobs into today's week).
- **C.** Keep `NULL` as its own bucket row in the weekly views.
- **D.** Keep only the most recent 12 weeks (excluding older postings).
- **Other (please describe):**

[Answer]: A

---

### Q4. How should `v_salary_by_category` treat postings that state a salary?
Currently `18` postings in `raw_jobs` have both `salary_min` and `salary_max`. PostgreSQL's `PERCENTILE_CONT(0.5)` calculates the exact median (middle value), ignoring `NULL`s automatically.

- **A. (Recommended)** Filter `WHERE salary_min IS NOT NULL OR salary_max IS NOT NULL`, compute `PERCENTILE_CONT(0.5)` for `median_salary_min` and `median_salary_max` (cast to `NUMERIC` rounded to 2 decimals), and count `COUNT(*)::bigint AS n_postings`. *Why:* Matches "only postings that state a salary" while remaining safe if future postings provide only min or only max.
- **B.** Require both `salary_min IS NOT NULL AND salary_max IS NOT NULL`.
- **C.** Same as A, without rounding the median values.
- **D.** Same as A, plus exclude non-positive salaries (`> 0`).
- **Other (please describe):**

[Answer]: A

---

### Q5. How should `v_company_hiring(company, postings, top_skill)` handle companies with 0 matched skills or tied top skills?
A company with 3 postings might mention `sql` and `python` equally often (2 postings each), or have 0 matched skills among our 24 regexes.

- **A. (Recommended)** Include all non-null companies (using `LEFT JOIN` so companies with 0 matched skills show `top_skill = NULL`), and break ties alphabetically by `skill ASC`. *Why:* Every company's real hiring volume is preserved, and tie-breaking is deterministic (same answer every query).
- **B.** Include only companies that have at least one matched skill (`INNER JOIN`).
- **C.** Break ties by each skill's overall global popularity across all postings.
- **D.** Join tied top skills together into a comma-separated string.
- **Other (please describe):**

[Answer]: A

---

### Q6. How should `sql/checks.sql` be structured so both `psql` and `scripts/check_data.py` can use it cleanly?
Each check counts **violations** (so `0` violations = `PASS`, `> 0` violations = `FAIL`).

- **A. (Recommended)** Write one named `SELECT` query per check in `sql/checks.sql`, tagged with `-- check: <name>`, returning a single integer violation count (`no_null_skill`, `no_orphan_job_skills`, `no_negative_counts`, `weekly_buckets_in_order`). *Why:* `sql/checks.sql` stays readable and directly runnable in `psql`, while `scripts/check_data.py` executes every check from that single file, prints `PASS`/`FAIL`, and exits non-zero if any fails.
- **B.** Write one combined `UNION ALL` query returning `(check_name, violations)` rows.
- **C.** Keep the check queries inside `scripts/check_data.py` and keep `sql/checks.sql` as a manual copy.
- **D.** Same as A, plus add a 5th check `all_views_non_empty` confirming every view has `>= 1` row.
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 2 notes archived:** Phase 2's `guide-docs/` has been moved untouched into `guide-history/phase-2/`, and Phase 3 uses a fresh `guide-docs/`.
2. **Read-only tables:** Views read strictly from `raw_jobs` and `job_skills`; those two tables and `sql/001_schema.sql` are **not** modified.
3. **Safe re-runs:** Every view uses `CREATE OR REPLACE VIEW`, so `scripts/run_views.py` can be run twice safely (note: column names and order match the prompt exactly).
4. **No API calls & no `.env` edits:** Phase 3 runs 100% locally against Postgres on `127.0.0.1:5432` (0 RapidAPI credits used).
5. **TDD workflow:** Because this phase creates SQL views and check scripts, our TDD red step writes `tests/test_views_and_checks.py` (testing the SQL check runner logic, view existence/columns, and real-or-expected failure before `sql/002_views.sql` / `scripts/run_views.py` / `scripts/check_data.py` exist) AND runs `python scripts/check_data.py` before the views exist if applicable, quoting real red output before green!
6. **Existing tests preserved:** `tests/test_config.py`, `tests/test_jsearch.py`, and `tests/test_skills.py` stay untouched and passing (run with bare `pytest`).
7. **Strict Phase 3 scope:** No Streamlit dashboard, FastAPI endpoints, or automation scripts are added in this phase.
