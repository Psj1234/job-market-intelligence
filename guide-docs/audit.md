# Audit Trail — Phase 7 (v2, Phase 1: Two Sources & Categories)

## Start, 2026-12-29T07:14:45Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 1 of 7 (project phase 7). v1 is done and tagged `v1.0`: JSearch ingestion into `raw_jobs`, regex skill extraction into `job_skills`, SQL views, a Streamlit dashboard, a FastAPI search API, and a weekly GitHub Actions workflow.

The platform needs many job categories and a second source. Today `raw_jobs.category` holds JSearch's employment type (for example `FULLTIME`), and only four data-role queries are ingested from JSearch (200 credits a month).
</context>

<task>
Add the `category` and `job_type` columns, add freehire as a second source, dedupe across sources, and rotate the JSearch categories weekly.
</task>

<rules>
- Schema: add `category TEXT` and `job_type TEXT` to `raw_jobs`. Backfill: copy the existing `category` value into `job_type`, then set `category` from the query group (`data_analytics` for the four existing queries).
- Category map: a Python dict of category → query keywords, e.g. `data_analytics`: ["data analyst", "data scientist", "business analyst", "analytics engineer"], plus at least `software_engineering`, `marketing`, `sales`, `finance`, `hr`, `design`, `operations`.
- freehire source, in `src/ingest/freehire.py`: `GET https://freehire.me/api/v1/jobs/search?q=<query>&countries=IN&limit=100&offset=<n>` — no auth. The response is `{"data": [ ... ], "meta": {"total", "limit", "offset"}}`; page with `offset` until enough rows or `meta.total`.
  Map: `public_slug` -> `source_job_id`, `title`, `company`, `location`, `description`, `category` (use the `category` field), `posted_at`, `apply_url` -> `url`, `source` = "freehire".
  Also insert its `skills` list into `job_skills` (normalise to our skill vocabulary, e.g. `powerbi` -> `power bi`, `data-analytics` -> `data analytics`).
- JSearch rows keep `source_job_id = stable_job_id(...)` and the regex skills; `category` from the query group; `job_type` from `job_employment_type` when present.
- Cross-source dedupe: the same posting from JSearch and freehire becomes one row. Match on normalised URL where present, otherwise on normalised title + company + location.
- Weekly workflow: `weekly_ingest.yml` runs freehire for all categories and JSearch for a rotating subset (e.g. 2 categories a week) so the 200 credits a month hold.
- freehire's free tier is personal / non-commercial use — note that in the README.
- Do not break the existing API, dashboard or tests.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. The freehire ingestion runs for at least 2 categories; `SELECT source, COUNT(*) FROM raw_jobs GROUP BY 1` shows both `jsearch` and `freehire`.
2. `SELECT COUNT(DISTINCT category) FROM raw_jobs` is 2 or more; the old rows have `job_type` set and no `FULLTIME` value left in `category`.
3. A duplicate check query finds 0 duplicate (title, company, location) pairs across sources.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the two-source ingestion with categories; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `28f12fd` / tag `v1.0` (clean working tree), checked live Postgres (`408` `jsearch` rows, employment types still in `category`, no `job_type` column), and probed live `freehire` API (`meta.total=202711`, HTML descriptions, `cities` array, redirect `apply_url`, compact/hyphenated `skills` slugs).
**Decision:** Waiting for student go-ahead to archive Phase 6 notes to `guide-history/phase-6/` and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-29T07:21:30Z
**Student said:** "proceed"
**Done:** Archived Phase 6 `guide-docs/` to `guide-history/phase-6/` (read-only), created fresh Phase 7 `guide-docs/guide-state.md` and `guide-docs/audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 data-grounded questions and 7 assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-29T07:33:08Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read `requirement-verification-questions.md` (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-29T07:50:49Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD migration, categories, skill normalisation, dedupe, `freehire` client, `run_ingest` update; Unit 2: workflow, README, live migration, `freehire` ingest & SQL checks). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-29T08:12:06Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering TDD (`tests/test_freehire_and_categories.py` red then green with bare `pytest`), `categories.py`, `normalise_skill()`, `dedupe.py`, `freehire.py`, `003_v2_categories.sql` / `migrate_v2.py`, `run_ingest.py` rotation, workflow/README updates, and live migration + `freehire` ingest + SQL checks. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code, SQL, or workflow YAML.

## Build — Started, 2026-12-29T08:26:44Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_freehire_and_categories.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Finish, 2026-12-29T12:22:29Z
**Student said:** "checked and approved — commit message: phase 7: categories, job type, freehire source"
**Done:** Ran Stage 6 end-to-end (`42 passed` in `pytest`, `migrate_v2.py` idempotent twice, `freehire` ingested `766` new rows across 8 categories with `34` deduped and `0` cross-source duplicates, `19` distinct categories, `0` employment types left in `category`, `check_data.py` 4/4 PASS, workflow & README updated). Updated `guide-state.md` and prepared staged commit with exact message `phase 7: categories, job type, freehire source`.
**Decision:** Phase 7 approved and ready to commit.
**Retrospective — What went well:** Probing the live `freehire` API and checking real Postgres values (`Full–time` with an en-dash) before writing the migration prevented silent backfill bugs and kept every existing test untouched (`42/42` green).
**Retrospective — What to change next phase:** Map `freehire`'s extra sub-categories (such as `financial_services` and `recruiting`) to the 8 top-level category groups at ingestion time and resolve the 1 pre-existing intra-JSearch duplicate pair so category-level analytics stay tidy.
