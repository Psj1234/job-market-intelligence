# Audit Trail — Phase 6 (Automation, Run Logging & Docs)

## Start, 2026-12-26T19:26:39Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 6 of 7, the last one. Phases 0-5 are done: ingestion, skill extraction, SQL views, the deployed dashboard and the search API all work.

There is no GitHub Actions workflow yet, no run log table, and the README is still the short placeholder from phase 0.
</context>

<task>
Add run logging, add the weekly GitHub Actions workflow and make it green, and write the README and the resume bullets.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- Add the table `ingest_runs(id, started_at, finished_at, source, query, rows_fetched, rows_upserted, status, error)` and log every run from `run_ingest.py` and `run_skills.py`.
- Add `.github/workflows/weekly_ingest.yml`: runs ingest + skills + views every Monday at 02:00 IST and fails on a non-zero exit. Secrets come from repository secrets (`DATABASE_URL`, `RAPIDAPI_KEY`); never print them. Weekly, not daily: the JSearch free plan has 200 request credits a month and one run costs about 20.
- The dashboard shows "last successful run" from `ingest_runs`.
- README: the question, the data source and its licence, an architecture diagram, the method, three findings with real numbers, limits, live links, how to run it.
- `RESUME_BULLETS.md` uses real numbers only — no invented figures.
- Screenshots go in `docs/`.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. After a local run, `ingest_runs` has rows — show the query output.
2. The GitHub Actions workflow is green on its first run, and a second manual run (`workflow_dispatch`) is green too.
3. The README is complete and both live links open.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the automated and documented project; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `e0e6044` (clean working tree), confirmed no `ingest_runs` table, `.github/workflows/`, `RESUME_BULLETS.md`, or `docs/` exist yet, and verified Monday 02:00 IST = Sunday 20:30 UTC (`30 20 * * 0`).
**Decision:** Waiting for student go-ahead to archive Phase 5 notes to `guide-history/phase-5/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-26T19:26:59Z
**Student said:** "proceed"
**Done:** Archived Phase 5 `guide-docs/` to `guide-history/phase-5/` (read-only), created fresh Phase 6 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and 7 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-26T19:32:41Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-26T19:33:41Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: `ingest_runs`, logging, URL normalisation, dashboard line, workflow YAML with TDD; Unit 2: real stats, `README.md`, `RESUME_BULLETS.md`, `docs/README.md`, live URLs & 2 green GitHub Actions runs). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-26T19:38:09Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 11 checkbox steps covering TDD (`tests/test_run_logging.py` red then green with bare `pytest`), `src/config.py`, `sql/001_schema.sql`, `run_ingest.py`, `run_skills.py`, `dashboard.py`, `.github/workflows/weekly_ingest.yml`, local `ingest_runs` verification, fresh DB stats, `README.md`, `RESUME_BULLETS.md`, `docs/README.md`, and 2 green GitHub Actions runs. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code, SQL, or workflow YAML.

## Build — Started, 2026-12-26T19:39:01Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_run_logging.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Workflow commit & push requested, 2026-12-26T20:17:31Z
**Student said:** "push workflow — commit message: phase 6: run logging, weekly workflow, README and resume bullets"
**Done:** Staging Phase 6 files (including `.github/workflows/weekly_ingest.yml` and `guide-history/phase-5/`), running secret key check on staged files, committing with the student's exact message, and pushing to `origin main`.
**Decision:** Trigger and verify the two GitHub Actions runs next (Step 11), then finalize Stage 7 (Finish).

## Finish — Requested update to 337 snapshot, 2026-12-27T06:19:35Z
**Student said:** "checked and approved — update the numbers to 337, commit message: phase 6: run logging, weekly workflow, README and resume bullets"
**Student said:** "checked and approved — update the numbers to 337, commit message: phase 6: run logging, weekly workflow and README"
**Done:** Queried fresh live Postgres stats for the `337`-posting snapshot (`301` companies, `1,162` skill links, `78.0%` coverage, SQL `51.3%`, Python `45.7%`, ML `26.7%`, `25` salary rows / `7.4%`, `0` duplicates), updated `README.md` and `RESUME_BULLETS.md`, updated `guide-docs/guide-state.md`, staged final Phase 6 files, ran staged-file key check (no matches), and committed with the student's latest message `phase 6: run logging, weekly workflow and README`.
**Decision:** Phase 6 (final phase) complete and committed.

**Retrospective:**
- *What went well:* Live CI verification caught the `30s` JSearch timeout immediately, `ingest_runs` logged both successes and the timeout failure with zero secret leaks, switching `run_skills.py` to batched `execute_values` cut remote runtime to seconds, and two consecutive `workflow_dispatch` runs passed cleanly with `0` duplicates.
- *What to change in the next phase:* Start new pipelines with batched SQL (`execute_values`) and generous HTTP timeouts plus transient-error retries from day one, and always keep documentation numbers tied directly to a fresh DB query.
