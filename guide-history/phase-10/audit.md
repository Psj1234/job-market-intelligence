# Audit Trail — Phase 10 (v2, Phase 4: Matching Engine & Apply-Click Tracking)

## Start, 2026-12-29T17:56:17Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 4 of 7 (project phase 10). Phase 9 is done: resumes are parsed into `user_skills`, accounts use JWT.

The API has no matching endpoint yet, and nothing records which jobs users apply to.
</context>

<task>
Build the matching engine and the endpoints the frontend will call: `/match`, `/jobs/{id}`, the new filters on `/search`, and the `/go/{job_id}` apply-click redirect.
</task>

<rules>
- Match score: combine skill overlap (the share of the job's skills the user has) with text similarity (TF-IDF cosine between the resume text or skills and the job description) into a 0–100 match %; return `matched_skills` and `missing_skills`.
- `GET /match?category=&location=&job_type=&limit=` (auth) → ranked jobs for the current user: match %, matched and missing skills, job fields, apply url.
- `GET /jobs/{id}` → job detail.
- Extend `GET /search` with `category`, `location` and `job_type` filters.
- `GET /go/{job_id}` → insert a row into `apply_clicks(id, job_id, user_id NULL, clicked_at)` and 302-redirect to `raw_jobs.url`.
- `GET /analytics/applies` → most-applied jobs, applies per category, applies per day.
- Evaluation: hand-label a sample of resume–job pairs and report a quality number (e.g. precision@10).
- Tests: the scoring function, `/match`, `/go` logging and redirect, `/analytics`.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `/match` returns ranked jobs with match % and missing skills (show the output).
2. `/go/{id}` logs a row in `apply_clicks` and returns a 302 to the job url.
3. `/analytics/applies` shows most-applied jobs and per-category counts.
4. The evaluation number is in the test report, and `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the matching engine and apply-click tracking; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `5696b83 phase 9: resume upload, retention and cleanup` (`src/api/main.py`, `requirements.txt`, `sql/001_schema.sql`, `guide-docs/guide-state.md`). Confirmed `apply_clicks`, matching module, `/match`, `/jobs/{id}`, `/go/{job_id}`, `/analytics/applies`, and `scikit-learn` do not exist yet.
**Decision:** Waiting for student go-ahead to archive Phase 9 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-29T17:57:06Z
**Student said:** "proceed"
**Done:** Archived Phase 9 docs to `guide-history/phase-9/` (read-only), cleaned stale Phase 9 docs from `guide-docs/`, created fresh Phase 10 `guide-state.md` and `audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-29T18:13:15Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read answered questions (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R7 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-29T18:18:49Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD matching engine, `apply_clicks` migration, `/match`, `/jobs/{id}`, extended `/search`, `/go/{job_id}`, `/analytics/applies`, offline `precision@10` eval; Unit 2: live migration x2, eval run, `127.0.0.1:8000` live checks, test report). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-29T18:19:27Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering TDD (`tests/test_matching_and_tracking.py` red then green), `apply_clicks` migration, `get_optional_current_user`, pure-Python `src/api/matching.py`, endpoints, `tests/eval_resume_jobs.json`, `scripts/evaluate_matching.py`, live migration x2, and `127.0.0.1:8000` verification. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-29T18:22:07Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_matching_and_tracking.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-29T18:42:03Z
**Student said:** "checked and approved — commit message: phase 10: matching engine and apply-click tracking"
**Done:** Completed Stage 6 end-to-end (`66 passed, 1 warning`, offline `Precision@10: 1.00`, `scripts/migrate_apply_clicks.py` idempotent twice, live `/match` ranked both `jsearch` and `freehire` jobs cleanly, `/jobs/{id}` `200`, filtered `/search` `200`, `/go/{id}` `302` logged `apply_clicks` row, `/analytics/applies` `200`, `localhost` grep empty). Updated `guide-state.md` and staged Phase 10 files + `guide-history/phase-9/` for commit `phase 10: matching engine and apply-click tracking`.
**Decision:** Phase 10 approved and ready to commit.
**Retrospective — What went well:** Writing pure-Python TF-IDF cosine similarity with `0.70/0.30` weighting avoided heavy ML dependencies, ran cleanly across 1,174 live jobs, and kept all 66 tests fast and green on the first pass.
**Retrospective — What to change next phase:** Add harder borderline postings (such as backend/ML/product roles sharing SQL or Python) to `tests/eval_resume_jobs.json` so `precision@10` evaluates ranking quality under tougher ambiguity.
