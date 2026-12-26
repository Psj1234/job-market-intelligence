# Audit Trail — Phase 4 (Dashboard & Deployment)

## Start, 2026-12-26T14:26:04Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 4 of 7. Phase 3 is done: the six views exist and return rows.

There is no dashboard yet: `src/app/` does not exist.
</context>

<task>
Create `src/app/dashboard.py` — the Streamlit dashboard on the views — and deploy it publicly on Streamlit Community Cloud.
</task>

<rules>
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
- Read only from the views, never from the raw tables.
- Sidebar filters: city (multi-select, options come from the data), minimum postings (slider).
- KPI row: total postings, distinct companies, top skill, share of postings naming SQL.
- Charts: top 15 skills (`v_top_skills`); weekly postings (`v_postings_weekly`); top skills for the selected city (`v_top_skills_by_city`). Table: `v_company_hiring`.
- Cache queries with `st.cache_data(ttl=3600)`.
- Every chart has a title and a one-line "so what" caption. An empty filter result shows a clear message, not an error.
- Deploy on Streamlit Community Cloud and put the live URL in the README.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `streamlit run src/app/dashboard.py` opens at `http://127.0.0.1:8501` and every filter works.
2. A public URL opens without login — print the URL.
3. No exception when a filter matches nothing.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the deployed dashboard; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `c537397` (remote `https://github.com/Psj1234/job-market-intelligence.git`), confirmed `src/app/` does not exist yet, noted uncommitted `.gitignore` (`.env.local`) and untracked `schema.sql`, and verified real view stats (`233` postings across `215` companies, max `4`, `sql` at `49.8%`, `28` weekly buckets).
**Decision:** Waiting for student go-ahead to archive Phase 3 notes to `guide-history/phase-3/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-26T14:30:45Z
**Student said:** "proceed"
**Done:** Archived Phase 3 `guide-docs/` to `guide-history/phase-3/` (read-only), created fresh Phase 4 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and 8 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-26T14:57:32Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1=C, Q2–Q6=A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-26T14:59:56Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD dashboard module + local verification; Unit 2: Streamlit Community Cloud deployment + `README.md` update). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-26T15:01:07Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 6 checkbox steps covering TDD (`tests/test_dashboard.py` red then green with bare `pytest`), `src/app/dashboard.py`, local Streamlit server + empty-filter check, Streamlit Community Cloud deployment with student's cloud Postgres Secret, live URL verification, `README.md` update, and `guide-docs/build/test-report.md`. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-26T15:02:07Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_dashboard.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Remote DB data sync requested, 2026-12-26T15:13:54Z
**Student said:** "copy data to remote"
**Done:** Started transactional copy of `233` `raw_jobs` rows and `811` `job_skills` rows from local Docker Postgres (`127.0.0.1:5432`) to the configured remote Postgres database (`task-617`), without printing or editing `.env`.
**Decision:** Verify remote view counts and `scripts/check_data.py`, then proceed with Streamlit Community Cloud deployment.

## Build — Live URL verified and README updated, 2026-12-26T17:59:46Z
**Student said:** "https://jobmarketintelligence.streamlit.app/"
**Done:** Verified the live URL returns `PAGE_STATUS=200 FINAL_URI=https://jobmarketintelligence.streamlit.app/ LENGTH=9782` with no redirect. Updated `README.md` with the Live Dashboard link and JSearch description, ticked Steps 5–6 in `code-generation-plan.md`, and finalized `guide-docs/build/test-report.md` and `guide-docs/guide-state.md`.
**Decision:** Waiting for student to run the Phase 4 done checks by hand (including opening the live URL in an incognito window) and approve moving to Stage 7 (Finish).

## Finish, 2026-12-26T18:06:14Z
**Student said:** "checked and approved — commit message: phase 4: Streamlit dashboard deployed"
**Done:** Student checked and approved Phase 4 (including the live URL `https://jobmarketintelligence.streamlit.app/`). Updated `guide-docs/guide-state.md`, staged Phase 4 files (plus `guide-history/phase-3/` archive), verified zero secret matches on staged files, and committed with the student's exact message.
**Decision:** Phase 4 complete and committed.

**Retrospective:**
- *What went well:* Testing `src/app/dashboard.py` with Streamlit `AppTest` caught that the remote cloud DB had `0` rows before deployment, and batch-syncing with `execute_values` copied all `233` jobs and `811` skill links in seconds with `0` API credits and passing data checks.
- *What to change in the next phase:* Check remote DB row counts and use batched SQL (`execute_values`) upfront when copying across regions, and keep `sys.path` / `AppTest` checks in every UI/API phase.
