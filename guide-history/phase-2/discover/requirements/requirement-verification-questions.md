# Requirement Verification Questions — Phase 2 (Skill Enrichment)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Nothing in the project code will be written until you answer these and approve the requirements, execution plan, and code generation plan.

---

## Questions

### Q1. Should regex patterns allow common US/UK spelling and hyphen variants?
Each skill has **one** regex pattern and one stored canonical name (for example, `data visualisation`). Indian job postings frequently write US spelling (`data visualization`) as well as UK spelling (`data visualisation`).

- **A. (Recommended)** Allow minor spelling/punctuation variants inside that single regex — specifically `data visuali[sz]ation`, `scikit[- ]learn`, `power[- ]bi`, `a/b[- ]testing`, `machine[- ]learning`, `deep[- ]learning` — while storing the exact canonical skill names from the prompt. *Why:* It keeps exactly 24 skills and 1 regex per skill, while avoiding missed matches caused by spelling differences.
- **B.** Match only the exact literal spelling listed in the prompt (e.g., `data visualisation` will not match `data visualization`).
- **C.** Also match short abbreviations like `sklearn` and `ML`/`DL` inside the regexes (higher chance of false positives).
- **D.** Allow variants and also add separate synonym rows in `job_skills` (would diverge from the 24-skill list).
- **Other (please describe):**

[Answer]: A

---

### Q2. How strict should word boundaries be around short skill names?
A regex **word boundary** (`\b`) makes sure a pattern matches a whole word — so `git` matches `"using git"` and `"Git"`, **not** `"digital"` or `"legitimate"`. A special case is `R`, which must match standalone capital `R` only (for example `"Python, R, SQL"`), not lowercase `r`, `"HR"`, or `"R&D"`.

- **A. (Recommended)** Use `\b...\b` (case-insensitive) for all 23 other skills, and use a strict case-sensitive boundary for `R` (`(?<![A-Za-z0-9&])R(?![A-Za-z0-9&])`) so `"R&D"` is excluded while `"R, SQL"` and `"R/Python"` match. *Why:* Prevents common false positives (`git` in `digital`, `r` in words, `R` in `R&D`) while still finding real mentions cleanly.
- **B.** Use plain `\bR\b` (case-sensitive) for `R` and `\b...\b` for the other 23 skills.
- **C.** Use `\b...\b` for all skills except `sql` (allowing `sql` inside `mysql`/`postgresql`/`nosql` too).
- **D.** Use plain substring matching without word boundaries (not recommended — many false positives).
- **Other (please describe):**

[Answer]: A

---

### Q3. How should we define "share of skills found only in the title"?
When we scan `title` and `description` separately, a skill match for a job can appear in `title` only, `description` only, or both.

- **A. (Recommended)** Print `title_only_skill_pairs / total_skill_pairs` as a percentage (plus the raw counts, e.g. `Skills found only in title: 12 / 840 (1.4%)`). *Why:* It directly matches the phrase "share of skills found only in the title" and gives a clear, easy-to-check number.
- **B.** Print the share of *jobs* that have at least one title-only skill.
- **C.** Print both (share of skill pairs that are title-only, and share of jobs with any title-only skill).
- **D.** Print raw counts only without percentages.
- **Other (please describe):**

[Answer]: A

---

### Q4. How should `run_skills.py` count "skill rows inserted" when run more than once?
`ON CONFLICT (job_id, skill) DO NOTHING` safely skips `(job_id, skill)` pairs that are already in `job_skills`.

- **A. (Recommended)** Count the actual **newly inserted** rows reported by Postgres (`RETURNING job_id`), and also print the total extracted `(job_id, skill)` pairs scanned. *Why:* On the first run it shows all inserted rows, and on a second run it honestly shows `0 newly inserted` (proving idempotency).
- **B.** Print only the total `(job_id, skill)` pairs extracted, without checking whether Postgres inserted or skipped them.
- **C.** Delete all rows in `job_skills` before inserting (does not use `ON CONFLICT DO NOTHING` to skip duplicates).
- **D.** Only scan jobs in `raw_jobs` that do not already appear in `job_skills` (would skip jobs updated with new descriptions later).
- **Other (please describe):**

[Answer]: A

---

### Q5. How should `NULL` (missing) `title` or `description` values be handled?
Some job postings can occasionally have an empty or `NULL` description or title.

- **A. (Recommended)** Treat `None` as an empty string `""` and scan both fields separately so every job in `raw_jobs` is included in the coverage report denominator. *Why:* No row crashes the pipeline, and coverage reflects all jobs stored in `raw_jobs`.
- **B.** Skip jobs where `description` is `NULL` or empty and exclude them from the coverage percentage.
- **C.** Raise an error if any job has a `NULL` `description`.
- **D.** Concatenate `title` and `description` first (losing the ability to easily spot title-only skills).
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 1 notes archived:** Phase 1's `guide-docs/` folder has been moved untouched to `guide-history/phase-1/`, and Phase 2 uses a fresh `guide-docs/`.
2. **Exact 24-skill list:** `SKILLS` contains exactly the 24 skills listed in the prompt (`sql`, `python`, `excel`, `power bi`, `tableau`, `r`, `pandas`, `numpy`, `scikit-learn`, `machine learning`, `deep learning`, `statistics`, `a/b testing`, `aws`, `azure`, `gcp`, `spark`, `airflow`, `dbt`, `etl`, `data visualisation`, `nlp`, `docker`, `git`).
3. **Existing schema unchanged:** `sql/001_schema.sql` stays as-is; Phase 2 reads `raw_jobs` and writes only to `job_skills`.
4. **No external API calls:** Phase 2 runs 100% locally against Postgres (0 RapidAPI credits used).
5. **Existing tests preserved:** `tests/test_config.py` and `tests/test_jsearch.py` stay untouched and passing; new unit tests go in `tests/test_skills.py`.
6. **Loopback only & no secrets:** Uses `src.config.DATABASE_URL` (`127.0.0.1:5432`); never opens, prints, or edits `.env`.
7. **Strict Phase 2 scope:** No analytics SQL views, Streamlit dashboard, or FastAPI code is added in this phase.
