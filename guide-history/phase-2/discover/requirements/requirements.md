# Requirements — Phase 2 (Skill Enrichment)

## Goal
Scan every job posting's `title` and `description` in `raw_jobs` for the 24 target skills, store unique `(job_id, skill)` rows in `job_skills` safely on re-runs, and print a coverage report.

## Functional Requirements (with tests)
- **R1. Skill patterns (`src/transform/skills.py`):** Define one compiled regex per skill for exactly these 24 canonical names: `sql`, `python`, `excel`, `power bi`, `tableau`, `r`, `pandas`, `numpy`, `scikit-learn`, `machine learning`, `deep learning`, `statistics`, `a/b testing`, `aws`, `azure`, `gcp`, `spark`, `airflow`, `dbt`, `etl`, `data visualisation`, `nlp`, `docker`, `git`.
  - Allow minor spelling/punctuation variants inside that single regex (`data visuali[sz]ation`, `scikit[- ]learn`, `power[- ]bi`, `a/b[- ]testing`, `machine[- ]learning`, `deep[- ]learning`).
  - Use case-insensitive `\b...\b` for the 23 non-`r` skills, and case-sensitive `(?<![A-Za-z0-9&])R(?![A-Za-z0-9&])` for `r` (so `"R, SQL"` matches, while `"r"`, `"HR"`, and `"R&D"` do not).
  - *Test:* `tests/test_skills.py` (TDD: red before code, green after) checks exact matches, US/UK & hyphen variants, word-boundary false positives (`git` vs `digital`), and case-sensitive `R` vs `r`/`HR`/`R&D`.
- **R2. Extraction helper (`extract_skills`):** Treat `None` as `""` and scan `title` and `description` separately, returning unique matched skills (and distinguishing title-only matches). *Test:* unit tests in `tests/test_skills.py` check `None` handling, deduplication, and title-only detection.
- **R3. Runner & coverage report (`src/transform/run_skills.py`):** Read `id, title, description` from `raw_jobs`, insert into `job_skills` using `ON CONFLICT (job_id, skill) DO NOTHING RETURNING job_id` inside a SQLAlchemy transaction, and print: total jobs scanned, total skill pairs extracted, newly inserted row count, share of jobs with ≥ 1 skill, and share of skill pairs found only in `title`. *Test:* run twice (first populates `job_skills`, second reports `0` newly inserted); top-10 SQL query returns sensible skills; bare `pytest` passes (including untouched `test_config.py` and `test_jsearch.py`).

## Guardrails
- **Idempotency:** `ON CONFLICT (job_id, skill) DO NOTHING` guarantees one row per `(job_id, skill)` across re-runs.
- **No false positives for `R`/`git`:** Strict regex boundaries prevent common substring collisions.
- **Scope & safety:** Do not alter `sql/001_schema.sql`, `tests/test_config.py`, or `tests/test_jsearch.py`; do not touch `.env`; use `127.0.0.1` only.
