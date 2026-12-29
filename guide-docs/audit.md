# Audit Trail — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

## Start, 2026-12-29T16:15:38Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 3 of 7 (project phase 9). Phase 8 is done: accounts with JWT and the `get_current_user` dependency.

No resume handling exists yet.
</context>

<task>
Add resume upload with parsing and skill extraction, the retention policy (10 or 30 days), and the daily cleanup job.
</task>

<rules>
- Tables:
  - `resumes(id, user_id REFERENCES users, file_name, file_bytes BYTEA, uploaded_at TIMESTAMPTZ DEFAULT NOW(), expires_at TIMESTAMPTZ NOT NULL)` — one row per user; a new upload replaces the old one.
  - `user_skills(user_id REFERENCES users, skill TEXT, PRIMARY KEY (user_id, skill))`.
- `POST /profile/resume` (auth, multipart): accepts a PDF only, max 5 MB; form field `retention_days` is 10 or 30 (default 10).
  - Parse the PDF text with pypdf; run the existing skill extractor on the text → write `user_skills`.
  - Insert or replace the `resumes` row with `expires_at = NOW() + retention_days`.
- `GET /profile/resume` (auth) → metadata only: file name, uploaded_at, expires_at, count of skills. Never return the bytes.
- `DELETE /profile/resume` (auth) → "Delete now": deletes the resume row AND the user's `user_skills`; the response says a new resume is needed.
- `GET /profile/skills` (auth) → the user's skills (still available after expiry).
- Daily cleanup: `.github/workflows/cleanup_resumes.yml` runs `DELETE FROM resumes WHERE expires_at < NOW()` — leaves `user_skills` alone.
- Never log resume text.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. Upload a PDF → `user_skills` filled, `resumes` has one row with `expires_at` 10 days out; a re-upload replaces the row and refreshes the expiry (show the query output).
2. `DELETE /profile/resume` removes the resume row and the user's skills.
3. A cleanup run deletes an expired resume row but leaves `user_skills`.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, resume upload, retention and cleanup; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `3946785 phase 8: user accounts and JWT auth` (`src/transform/skills.py`, `requirements.txt`, `sql/001_schema.sql`, `guide-docs/guide-state.md`, and `.github/workflows/`). Confirmed `extract_skills()` and `python-multipart` exist, `pypdf` is not yet installed, and `resumes`/`user_skills` and `cleanup_resumes.yml` do not exist yet.
**Decision:** Waiting for student go-ahead to archive Phase 8 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-29T16:18:33Z
**Student said:** "proceed"
**Done:** Archived Phase 8 docs to `guide-history/phase-8/` (read-only), cleaned stale Phase 8 docs from `guide-docs/`, created fresh Phase 9 `guide-state.md` and `audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-29T16:31:57Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read answered questions (Q1–Q6 all A, with Q3 note to return a short message when extracted PDF text is blank; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R6 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-29T16:51:08Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD tests, `pypdf`, `resumes`/`user_skills` migration, `src/api/resume.py`, `/profile/*` routes, cleanup script & workflow; Unit 2: live migration x2, end-to-end upload/re-upload/cleanup/delete checks on `127.0.0.1:8000`, test report). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-29T16:52:14Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering TDD (`tests/test_resume.py` red then green), `pypdf`, `sql/005_resumes.sql` / `scripts/migrate_resumes.py`, `src/api/resume.py`, `/profile/*` routes, `scripts/cleanup_resumes.py`, `.github/workflows/cleanup_resumes.yml`, live migration x2, and end-to-end PDF/cleanup/delete checks. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code or installing packages.

## Build — Started, 2026-12-29T16:53:36Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_resume.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-29T17:47:39Z
**Student said:** "checked and approved — commit message: phase 9: resume upload, retention and cleanup"
**Done:** Completed Stage 6 end-to-end (`59 passed, 1 warning`, `scripts/migrate_resumes.py` idempotent twice, live upload `10`-day default → re-upload `30`-day replacing row/skills → expiry cleanup deleting `1` resume while preserving `user_skills` → `DELETE /profile/resume` removing both rows, `localhost` grep empty). Updated `guide-state.md` and staged Phase 9 files + `guide-history/phase-8/` for commit `phase 9: resume upload, retention and cleanup`.
**Decision:** Phase 9 approved and ready to commit.
**Retrospective — What went well:** Building a tiny pure-Python valid PDF inside tests, validating `%PDF-` magic bytes + 5 MB cap, and using Postgres `make_interval(days => :retention_days)` made both unit tests and live Postgres verification fast, safe, and free of external fixtures.
**Retrospective — What to change next phase:** Add OCR fallback for scanned PDFs and expand skill patterns beyond data roles so matching works equally well across all 8 job categories.
