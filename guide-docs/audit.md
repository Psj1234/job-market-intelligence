# Audit Trail — Phase 2 (Skill Enrichment)

## Start, 2026-12-25T19:37:41Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 2 of 7. Phase 1 is done: `raw_jobs` holds 100 or more postings from JSearch, written by `src/ingest/run_ingest.py`. `job_skills` is empty.

There is no skill-extraction code yet: `src/transform/` does not exist.
</context>

<task>
Create `src/transform/skills.py` and `src/transform/run_skills.py` so that every job's title and description is scanned for skills and stored in `job_skills`, with a coverage report printed.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- Skill list, one regex pattern each: sql, python, excel, power bi, tableau, r (a standalone capital R only, case-sensitive), pandas, numpy, scikit-learn, machine learning, deep learning, statistics, a/b testing, aws, azure, gcp, spark, airflow, dbt, etl, data visualisation, nlp, docker, git.
- Scan `title` + `description`; one row per (job_id, skill); insert with `ON CONFLICT DO NOTHING`.
- Print a coverage report: share of jobs with at least one skill; share of skills found only in the title.
- Keep `tests/test_config.py` and the phase 1 tests passing; add new tests in a new file.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `python -m src.transform.run_skills` prints the number of skill rows inserted and the coverage report.
2. `SELECT skill, COUNT(*) FROM job_skills GROUP BY 1 ORDER BY 2 DESC LIMIT 10` returns sensible skills.
3. `pytest` passes.
4. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, skill extraction into `job_skills`; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `6376503` (clean working tree), confirmed `src/transform/` does not exist yet, and confirmed `tests/test_config.py` and `tests/test_jsearch.py` are present.
**Decision:** Waiting for student go-ahead to archive Phase 1 notes to `guide-history/phase-1/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-25T19:45:21Z
**Student said:** "proceed"
**Done:** Archived Phase 1 `guide-docs/` to `guide-history/phase-1/` (read-only), created fresh Phase 2 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 5 questions and 7 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-25T19:57:08Z
**Student said:** "I have answered the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q5 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R3 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-25T20:04:16Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD skill extractor; Unit 2: `run_skills.py`, double run, top-10 SQL query, and spot-check). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-25T20:07:09Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 7 checkbox steps covering TDD (`tests/test_skills.py` red then green with bare `pytest`), `src/transform/skills.py`, `src/transform/run_skills.py`, double run idempotency check, top-10 SQL query, spot-check on real rows, and `guide-docs/build/test-report.md`. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-25T20:08:09Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_skills.py` and ran bare `pytest` (red: `ModuleNotFoundError: No module named 'src.transform'`). Created `src/transform/__init__.py` and `src/transform/skills.py`.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-26T05:00:59Z
**Student said:** "approved"
**Done:** Student checked and approved Phase 2. Updated `guide-docs/guide-state.md`, staged Phase 2 files (plus `guide-history/phase-1/` archive), and ran the staged-file key check (no matches).
**Decision:** Ready to commit once the student asks and provides a commit message.

**Retrospective:**
- *What went well:* Spot-checking real matched snippets confirmed zero false positives for `r`, `git`, and `data visualisation`, and proved US/UK spelling tolerance caught real `"data visualization"` matches. Running `run_skills` twice cleanly verified `ON CONFLICT DO NOTHING` (`811 → 0` newly inserted).
- *What to change in the next phase:* Keep spot-checking real Postgres query outputs on tricky edge cases (like `NULL` values and string variants), and continue using bare `pytest` for every TDD red/green run.
