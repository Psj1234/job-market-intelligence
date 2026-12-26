# Audit Trail — Phase 5 (FastAPI Search API)

## Start, 2026-12-26T18:17:02Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 5 of 7. Phase 4 is done: the data is in Postgres, the views exist, and the dashboard is deployed.

There is no API yet: `src/api/` does not exist.
</context>

<task>
Add a FastAPI service in `src/api/main.py` with `GET /search`, `GET /skills` and `GET /stats`, with tests, and deploy it.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- `GET /search?q=&city=&limit=` searches `raw_jobs.title` and `description` (ILIKE or Postgres tsvector) and returns job id, title, company, city, url, posted_at and matched skills.
- `GET /skills?city=` returns the top skills for a city from `v_top_skills_by_city`.
- `GET /stats` returns total postings, distinct companies, the date range and the last ingest time.
- Pydantic response models; `limit` capped at 100; a clear 422 when `q` is missing.
- Tests use FastAPI `TestClient`; the database is mocked or a small fixture, so the tests need no live Postgres.
- Deploy on Render or Hugging Face Spaces and put the public URL in the README.
- Use `127.0.0.1` in commands and docs.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `uvicorn src.api.main:app --reload` serves `/docs`, and it loads.
2. `curl "http://127.0.0.1:8000/search?q=power%20bi"` returns results — show the output.
3. `pytest` passes.
4. The public URL is printed and opens.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the search API; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `a7945df` (clean working tree), confirmed `src/api/` does not exist yet, and caught that `httpx` (required by FastAPI `TestClient`) is missing from `.venv`.
**Decision:** Waiting for student go-ahead to archive Phase 4 notes to `guide-history/phase-4/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-26T18:18:04Z
**Student said:** "proceed"
**Done:** Archived Phase 4 `guide-docs/` to `guide-history/phase-4/` (read-only), created fresh Phase 5 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and 7 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-26T18:55:14Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-26T18:56:00Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: `httpx` + TDD FastAPI service + local `uvicorn`/`curl` checks; Unit 2: Render deployment + live URL verification + `README.md`). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-26T18:56:53Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 7 checkbox steps covering `httpx`, TDD (`tests/test_api.py` red then green with bare `pytest`), `src/api/main.py`, local `uvicorn` + `curl` checks on `127.0.0.1:8000`, Render deployment, live URL verification, `README.md` update, and `guide-docs/build/test-report.md`. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-26T18:57:53Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Added `httpx` to `requirements.txt`, installing it into `.venv`, and created `tests/test_api.py` for the TDD red run.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Live Render URL verified and README updated, 2026-12-26T19:16:15Z
**Student said:** "https://job-market-intelligence-zqzz.onrender.com"
**Done:** Verified live Render endpoints (`/docs` HTTP `200`, `/stats` HTTP `200`, `/search` missing `q` HTTP `422`, `/search?q=power%20bi&limit=2` HTTP `200`, `/skills?city=Bengaluru` HTTP `200`). Updated `README.md` with Live Search API link and local `uvicorn` quickstart, ticked Steps 6–7 in `code-generation-plan.md`, and finalized `guide-docs/build/test-report.md` and `guide-docs/guide-state.md`.
**Decision:** Waiting for student to run the Phase 5 done checks by hand and approve moving to Stage 7 (Finish).

## Finish, 2026-12-26T19:19:39Z
**Student said:** "checked and approved — commit message: phase 5: FastAPI search service deployed on Render"
**Done:** Student checked and approved Phase 5 (including live Render URL `https://job-market-intelligence-zqzz.onrender.com`). Updated `guide-docs/guide-state.md`, staged Phase 5 files (plus `guide-history/phase-4/` archive), verified zero secret matches on staged files, and committed with the student's exact message.
**Decision:** Phase 5 complete and committed.

**Retrospective:**
- *What went well:* Checking `httpx` during Start caught the missing `TestClient` dependency before Build, and live probes confirmed every endpoint (`/docs`, `/search`, `/skills`, `/stats`, and `422` validation) works identically locally and on Render.
- *What to change in the next phase:* Always apply FastAPI dependency overrides on validation/error tests too (since `Depends(get_db)` executes before `422` responses), so unit tests can never accidentally hit a real DB or print a connection traceback.
