# Audit Trail — Phase 3 (Analytics SQL & Data Checks)

## Start, 2026-12-26T05:15:06Z
**Student said:**
```text
<role>
Act as a careful Python and SQL engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 3 of 7. Phases 0-2 are done: `raw_jobs` and `job_skills` are filled. No SQL views exist yet, and there is no data-check script.
</context>

<task>
Add `sql/002_views.sql` with the six views below, `scripts/run_views.py` to apply it, `sql/checks.sql` with the data checks, and `scripts/check_data.py` to run them.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- Views and their columns:
  - `v_top_skills(skill, postings, share_pct)`
  - `v_top_skills_by_city(city, skill, postings)`
  - `v_skill_trend_weekly(week, skill, postings)`
  - `v_postings_weekly(week, postings)`
  - `v_salary_by_category(category, median_salary_min, median_salary_max, n_postings)` — only postings that state a salary
  - `v_company_hiring(company, postings, top_skill)`
- The views read only from `raw_jobs` and `job_skills`; do not change those tables.
- `scripts/check_data.py` prints PASS or FAIL for each check and exits non-zero if any check fails. Checks: no null skill, no orphan `job_skills` rows, no negative counts, weekly buckets in order.
- `scripts/run_views.py` can be run twice safely.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `python scripts/run_views.py` succeeds, twice.
2. Every view returns rows; show `SELECT COUNT(*)` for each.
3. `python scripts/check_data.py` exits 0 and prints each check PASS.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the SQL views and data checks; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `6a81b3d` (clean working tree) and inspected real `raw_jobs` distributions (`233` total, `18` with salary, `205` with `posted_at`, `28` distinct weeks, 4 categories, `location` includes `India` and `Anywhere`).
**Decision:** Waiting for student go-ahead to archive Phase 2 notes to `guide-history/phase-2/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-26T05:21:31Z
**Student said:** "proceed"
**Done:** Archived Phase 2 `guide-docs/` to `guide-history/phase-2/` (read-only), created fresh Phase 3 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 data-grounded questions and 7 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-26T05:42:37Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R4 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-26T05:44:04Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD tests + `check_data.py`/`checks.sql` + `002_views.sql`/`run_views.py`; Unit 2: live double apply, view counts/samples, and `check_data.py`). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-26T05:45:39Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 9 checkbox steps covering TDD (`tests/test_views_and_checks.py` red then green with bare `pytest`), `sql/checks.sql`, `scripts/check_data.py`, `sql/002_views.sql`, `scripts/run_views.py`, double run, view counts & samples, and `guide-docs/build/test-report.md`. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code or SQL.

## Build — Started, 2026-12-26T05:46:41Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_views_and_checks.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-26T05:51:44Z
**Student said:** "approved"
**Done:** Student checked and approved Phase 3. Updated `guide-docs/guide-state.md`, staged Phase 3 files (plus `guide-history/phase-2/` archive), and ran the staged-file key check (no matches).
**Decision:** Ready to commit once the student asks and provides a commit message.

**Retrospective:**
- *What went well:* Inspecting real `raw_jobs` distributions during Start shaped crisp SQL design decisions (salary nulls, `posted_at` nulls, `India`/`Anywhere` locations), and every view, column, data check, and test passed on the first run.
- *What to change in the next phase:* Keep querying real Postgres view outputs before building the Streamlit dashboard so chart ranges and labels match the actual dataset (`28` weeks across 2012–2026, `18` salary rows, etc.).
