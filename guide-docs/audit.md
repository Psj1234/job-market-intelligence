# Audit Trail — Phase 1 (JSearch Ingestion)

## Start, 2026-12-25T18:49:48Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform, phase 1 of 7. Phase 0 is done: Postgres runs from `docker compose`, `sql/001_schema.sql` is applied (`raw_jobs` and `job_skills` exist), `src/config.py` loads `.env`, and `pytest` passes.

The Adzuna API could not be used (its account could not be activated), so this phase switches the data source to **JSearch** — Google for Jobs results through RapidAPI. Phase 0's `.env.example`, `src/config.py` and your `.env` still hold Adzuna variables; replace them in this phase. There is no ingestion code yet: `src/ingest/` does not exist and `raw_jobs` is empty.
</context>

<task>
Replace the Adzuna settings with JSearch settings, then create `src/ingest/jsearch.py` and `src/ingest/run_ingest.py` so that `python -m src.ingest.run_ingest --pages 5` fetches data-role job postings in India from JSearch for the four queries and stores them in `raw_jobs` without duplicates.
</task>

<rules>
- Settings: in `.env.example`, `src/config.py` and your `.env`, replace `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` and `ADZUNA_COUNTRY` with `RAPIDAPI_KEY` and `JSEARCH_COUNTRY` (default `in`). Keep `DATABASE_URL` as it is.
- `fetch_page(query, num_pages)` calls `GET https://jsearch.p.rapidapi.com/search-v2` with headers `X-RapidAPI-Key: <RAPIDAPI_KEY>` and `X-RapidAPI-Host: jsearch.p.rapidapi.com`, and params `query`, `country`, `num_pages`, `date_posted` (default `all`). The query text is `<keyword> jobs in India`, e.g. `data analyst jobs in India`.
- The response is `{"status": "OK", "data": {"jobs": [ ... ], "cursor": "..."}}`. `normalise(job)` maps: `job_id` -> `source_job_id`, `job_title` -> `title`, `employer_name` -> `company`, `job_city` (fall back to `job_location`) -> `location`, `job_description` -> `description`, `job_min_salary` -> `salary_min`, `job_max_salary` -> `salary_max`, `job_employment_type` -> `category`, `job_posted_at_datetime_utc` -> `posted_at`, `job_apply_link` -> `url`; `source` is `"jsearch"`.
- `QUERIES = ["data analyst", "data scientist", "business analyst", "analytics engineer"]`; `--pages` is the number of result pages per query (1-20) and defaults to 5; upsert with `ON CONFLICT (source, source_job_id)`.
- The free plan has 200 request credits a month and each page of up to 10 jobs costs one credit: print the credits used in the run.
- Print rows fetched and rows upserted per query.
- On HTTP 429 or 5xx, wait briefly and retry once; then raise a clear error. Never log the API key or the request headers.
- Tests for `normalise()` with a small fake JSearch JSON payload go in a new test file. Do not edit `tests/test_config.py`.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. `python -m src.ingest.run_ingest --pages 5` runs to completion and prints per-query counts and credits used.
2. `SELECT COUNT(*) FROM raw_jobs` is 100 or more after the first run.
3. Running the same command a second time adds no duplicate rows.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the working ingestion pipeline; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at commit `f7501ed`, confirmed `.env` exists (untouched), confirmed `src/config.py` and `.env.example` still use `ADZUNA_*`, confirmed `src/ingest/` does not exist yet, and noted `.agents/rules/guide-workflow.md` has uncommitted local edits.
**Decision:** Waiting for student go-ahead to archive Phase 0 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-25T18:51:46Z
**Student said:** "proceed"
**Done:** Archived Phase 0 `guide-docs/` to `guide-history/phase-0/` (read-only), created fresh Phase 1 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and 9 assumptions.
**Decision:** Waiting for student answers to the questions before writing `requirements.md`.

## Requirements — Drafted, 2026-12-25T18:58:40Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R4 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-25T18:59:17Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: config + TDD JSearch client; Unit 2: ingestion runner + live runs & duplicate check). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-25T18:59:53Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering JSearch config, TDD (`tests/test_jsearch.py` red then green with bare `pytest`), `src/ingest/jsearch.py`, `src/ingest/run_ingest.py`, two live runs (`--pages 5`), SQL count/duplicate checks, and `guide-docs/build/test-report.md`. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code.

## Build — Started, 2026-12-25T19:00:34Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Updated `.env.example` and `src/config.py` for JSearch (Steps 1–2) and created `tests/test_jsearch.py` for the TDD red run. Did not touch `.env` or `tests/test_config.py`.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-25T19:23:18Z
**Student said:** "approved"
**Done:** Student checked and approved Phase 1. Updated `guide-docs/guide-state.md`, staged Phase 1 files (leaving `.agents/rules/guide-workflow.md` unstaged since it had pre-existing local edits), and ran the staged-file key check (no matches).
**Decision:** Ready to commit once the student asks and provides a commit message.

**Retrospective:**
- *What went well:* Checking real rows (URL duplicates and decoded IDs) instead of trusting `duplicate_keys = 0` caught a hidden JSearch `/search-v2` rotating `job_id` bug and kept `raw_jobs` clean at `233` unique postings with `0` duplicates. Running bare `pytest` from Phase 0's retrospective also worked cleanly throughout.
- *What to change in the next phase:* Always inspect a sample of real database rows and duplicate URL/content counts after any external API ingestion, and budget verification API credits upfront before running live calls.
