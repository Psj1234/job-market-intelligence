# Code Generation Plan — Phase 2 (Skill Enrichment)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Skill regex extractor (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_skills.py` testing:
  - exact 24 canonical skill names matching the prompt list
  - extracting multiple skills from `title` and `description` with no duplicates
  - US/UK spelling and hyphen variants (`data visualization` → `data visualisation`, `scikit learn` → `scikit-learn`, `power-bi` → `power bi`, `a/b-testing` → `a/b testing`, `machine-learning` → `machine learning`, `deep-learning` → `deep learning`)
  - word-boundary false-positive checks (`git` vs `"digital"`, `aws` vs `"laws"`, `r` vs lowercase `"r"`, `"HR"`, `"R&D"`, while `"R, SQL"` and `"R/Python"` match)
  - `None` handling for `title` and `description`
  - `title_only` skill detection (`extract_job_skills`)
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 2 (TDD — Green):** Create `src/transform/__init__.py` and `src/transform/skills.py` with `SKILL_PATTERNS` (24 compiled regexes), `extract_skills(text) -> set[str]`, and `extract_job_skills(title, description) -> tuple[set[str], set[str]]`.
- [x] **Step 3:** Run `.\.venv\Scripts\pytest.exe -v` and verify all tests pass (including untouched `tests/test_config.py` and `tests/test_jsearch.py`).

## Unit 2: Database loader, coverage report, and SQL verification
- [x] **Step 4:** Create `src/transform/run_skills.py` to:
  - read `id, title, description` from `raw_jobs` using `src.config.DATABASE_URL`
  - call `extract_job_skills(title, description)` per job
  - insert `(job_id, skill)` pairs into `job_skills` inside a single SQLAlchemy transaction with `ON CONFLICT (job_id, skill) DO NOTHING RETURNING job_id`
  - print total jobs scanned, total skill pairs extracted, newly inserted rows count, share of jobs with ≥ 1 skill, and share of skill pairs found only in `title`.
- [x] **Step 5:** Ensure Postgres is healthy (`docker compose up -d --wait db`), run `.\.venv\Scripts\python.exe -m src.transform.run_skills` **twice** (Run 1 populates `job_skills`; Run 2 reports `0` newly inserted). Record both real outputs.
- [x] **Step 6:** Run `SELECT skill, COUNT(*) FROM job_skills GROUP BY 1 ORDER BY 2 DESC LIMIT 10;` and a quick spot-check on real `r` / `git` / `data visualisation` matches to verify no obvious false positives.
- [x] **Step 7:** Run final bare `.\.venv\Scripts\pytest.exe -v`, confirm `tests/test_config.py` and `tests/test_jsearch.py` are untouched, and write `guide-docs/build/test-report.md` quoting every real output (red, then green, plus live runs and SQL outputs).

## Success criteria mapped to steps
1. `python -m src.transform.run_skills` prints skill rows inserted and coverage report → **Step 5**
2. `SELECT skill, COUNT(*) FROM job_skills GROUP BY 1 ORDER BY 2 DESC LIMIT 10` returns sensible skills → **Step 6**
3. `pytest` passes → **Step 3, Step 7**
4. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 3, Step 7**
