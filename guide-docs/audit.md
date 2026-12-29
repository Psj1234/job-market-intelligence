# Audit Trail — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

## Start, 2026-12-29T12:33:02Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 2 of 7 (project phase 8). Phase 7 is done: `raw_jobs` has `category` and `job_type`, two sources (jsearch, freehire) ingest, cross-source dedupe works.

There are no users: the API is public and nothing is tied to a person.
</context>

<task>
Add user accounts: a `users` table, signup and login endpoints with hashed passwords and JWT tokens, and an auth dependency later phases use.
</task>

<rules>
- `users(id, email UNIQUE, password_hash, created_at)`. Hash passwords with bcrypt (passlib[bcrypt] or the bcrypt package).
- `POST /auth/signup {email, password}` → creates the user; reject a duplicate email and a password shorter than 8 characters.
- `POST /auth/login {email, password}` → returns `{"access_token": "...", "token_type": "bearer"}`; a JWT signed with `JWT_SECRET` from `.env`, expiry 24 hours.
- `GET /auth/me` → the current user (needs the token).
- A FastAPI dependency `get_current_user` reading the `Authorization: Bearer` header; 401 on a missing or invalid token.
- Tests with TestClient: signup, duplicate signup, login, wrong password, invalid token, `/auth/me`.
- Do not require auth on the existing `/search`, `/skills`, `/stats` endpoints — they stay public.
- Never log passwords or tokens.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. signup → login → `/auth/me` works end to end (show the curl output).
2. A wrong password returns 401; a bad token returns 401.
3. `SELECT email FROM users` shows the new user, and `password_hash` is not the plain password.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, accounts with JWT auth; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `5d1a98f phase 7: categories, job type, freehire source` (`src/api/main.py`, `src/config.py`, `requirements.txt`, `.env.example`, `sql/001_schema.sql`, `guide-docs/guide-state.md`, and `pip list`). Did not open `.env`. Reported baseline status (no `users` table, no `/auth/*` routes, no `bcrypt`/`PyJWT` installed yet, 42 baseline tests green).
**Decision:** Waiting for student go-ahead to archive Phase 7 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-29T12:33:46Z
**Student said:** "proceed"
**Done:** Archived Phase 7 docs to `guide-history/phase-7/` (read-only), cleaned stale Phase 7 docs from `guide-docs/`, created fresh Phase 8 `guide-state.md` and `audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-29T12:48:48Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read answered questions (Q1–Q6 all A; no conflicts) and wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-29T12:51:33Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD auth tests, `bcrypt`/`PyJWT`, `users` migration, `src/api/auth.py`, `/auth/*` routes; Unit 2: live migration x2, `127.0.0.1` `curl` end-to-end checks, DB check, test report). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-29T12:52:38Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering TDD (`tests/test_auth.py` red then green), `bcrypt`/`PyJWT`, `JWT_SECRET`, `sql/004_users.sql` / `scripts/migrate_users.py`, `src/api/auth.py`, `/auth/*` routes, live migration x2, and `127.0.0.1` `curl` checks. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code or installing packages.

## Build — Started, 2026-12-29T12:54:07Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_auth.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-29T16:12:12Z
**Student said:** "checked and approved — commit message: phase 8: user accounts and JWT auth"
**Done:** Ran Stage 6 end-to-end (`50 passed` in `pytest`, `scripts/migrate_users.py` idempotent twice, `curl` verified `signup` 201 → `login` 200 → `/auth/me` 200, wrong password 401, bad token 401, `/stats` still public 200, Postgres verified `$2b$` bcrypt hash and `is_hashed=True`, `localhost` grep empty). Updated `guide-state.md` and staged Phase 8 files + `guide-history/phase-7/` for commit `phase 8: user accounts and JWT auth`.
**Decision:** Phase 8 approved and ready to commit.
**Retrospective — What went well:** Using `bcrypt` directly with `PyJWT`, extracting `get_db` into `src/api/database.py`, and using `HTTPBearer(auto_error=False)` kept the auth code clean with zero circular imports and returned `401` consistently without breaking any existing route or test (`50/50` green).
**Retrospective — What to change next phase:** Add simple login rate limiting and clean up the `student_phase8@example.com` smoke-test account once manual checks wrap up, and remember to set `JWT_SECRET` in Render before calling `/auth/*` in production.
