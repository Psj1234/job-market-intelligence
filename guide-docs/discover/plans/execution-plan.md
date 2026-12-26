# Execution Plan — Phase 2 (Skill Enrichment)

This plan splits Phase 2 into two small units of work, built test-first (TDD) and verified with bare `pytest` plus real Postgres queries.

## Unit 1: Skill regex extractor (TDD)
1. **Test first (red): create `tests/test_skills.py`** — test:
   - exact count of 24 canonical skill patterns matching the prompt list
   - extracting multiple skills across `title` and `description` with no duplicates
   - US/UK spelling and hyphen variants (`data visualization` → `data visualisation`, `scikit learn` → `scikit-learn`, `power-bi` → `power bi`, `a/b-testing` → `a/b testing`, `machine-learning` → `machine learning`, `deep-learning` → `deep learning`)
   - strict word boundaries (`git` does not match `"digital"`, `aws` does not match `"laws"`, `r` does not match lowercase `"r"`, `"HR"`, or `"R&D"`, while `"R, SQL"` and `"R/Python"` do match)
   - `None` `title` or `description` handled safely as empty string
   - `title_only` skill detection returns only skills present in `title` and absent from `description`
   Run bare `pytest` and quote the failing output (`ModuleNotFoundError`).
2. **Create `src/transform/__init__.py` and `src/transform/skills.py`** — define `SKILL_PATTERNS` (compiled dict for all 24 canonical skills) plus `extract_skills(text) -> set[str]` and `extract_job_skills(title, description) -> tuple[set[str], set[str]]` returning `(all_skills, title_only_skills)`.
3. **Verify (green)** — run bare `pytest` and confirm all tests pass (including untouched `test_config.py` and `test_jsearch.py`).

## Unit 2: Database loader, coverage report, and SQL verification
4. **Create `src/transform/run_skills.py`** — read `id, title, description` from `raw_jobs`, extract `(all_skills, title_only_skills)` for each job, insert `(job_id, skill)` pairs into `job_skills` inside a single SQLAlchemy transaction with `ON CONFLICT (job_id, skill) DO NOTHING RETURNING job_id`, count newly inserted rows accurately, and print the coverage report (jobs scanned, total pairs extracted, rows newly inserted, share of jobs with ≥ 1 skill, share of skill pairs found only in `title`).
5. **Run and verify** — ensure Postgres is healthy, run `python -m src.transform.run_skills` twice (confirming run 1 inserts rows and prints coverage; run 2 reports `0` newly inserted), run `SELECT skill, COUNT(*) FROM job_skills GROUP BY 1 ORDER BY 2 DESC LIMIT 10;`, inspect a few real matched rows (especially `r`, `git`, and `data visualisation` if present) to sanity-check false positives, and run final bare `pytest`.

## Tests to write and run
- `tests/test_skills.py` (TDD: red before `src/transform/skills.py`, green after).
- Existing `tests/test_config.py` and `tests/test_jsearch.py` (untouched), run via bare `pytest`.
- Live Postgres checks: `run_skills` run twice + top-10 skill counts + false-positive spot-check query.

## What we will not do
- Will not call RapidAPI or touch `.env` (0 API credits used).
- Will not edit `sql/001_schema.sql`, `tests/test_config.py`, or `tests/test_jsearch.py`.
- Will not build analytics SQL views, Streamlit dashboard, or FastAPI endpoints (later phases).
- Will not use `localhost` anywhere (only `127.0.0.1`).
