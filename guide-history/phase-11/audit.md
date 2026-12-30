# Audit Trail — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

## Start, 2026-12-29T18:58:51Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 5 of 7 (project phase 11). The backend endpoints are ready: `/auth`, `/profile`, `/match`, `/jobs/{id}`, `/search`, `/go/{id}`, `/analytics/applies`.

There is no real UI yet — the Streamlit page is an analytics view, not a product UI.
</context>

<task>
Create the Next.js app in `frontend/` — auth pages, resume upload, the "For you" feed with filters, job detail with apply, search, and profile — and deploy it on Vercel.
</task>

<rules>
- `frontend/` with `create-next-app` (App Router, TypeScript, Tailwind).
- Pages: `/` landing, `/login`, `/signup`, `/upload` (resume + the 10/30-day retention choice), `/for-you` (feed with category / location / job_type filters), `/jobs/[id]` (detail + Apply button → `/go/{id}` opens in a new tab), `/search`, `/profile` (skills, expiry date, Delete now).
- API base URL from `NEXT_PUBLIC_API_URL`; store the JWT (cookie or localStorage) and send `Authorization: Bearer`.
- Enable CORS on FastAPI for the Next.js origin (local and the Vercel domain).
- Show the last pipeline run if available; show a loading message for the Render cold start.
- Deploy on Vercel with Root Directory = `frontend`.
- Keep the backend `pytest` green.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. The public Vercel URL opens; sign up → upload → "For you" feed → job detail → Apply opens the source link in a new tab.
2. The filters change the feed; Delete now asks for a new resume.
3. The backend `pytest` still passes.
4. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the Next.js frontend; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `8a4fcf3 phase 10: matching engine and apply-click tracking` (`guide-docs/guide-state.md`, `src/config.py`, Node `v22.22.0` / npm `10.9.4` / `npx` present, `frontend/` absent, no `pnpm`/`vercel` CLI). Noted local commits `5d1a98f`..`8a4fcf3` are not pushed yet (needed on Render + `JWT_SECRET` for Vercel deployment).
**Decision:** Waiting for student go-ahead to archive Phase 10 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-29T18:59:15Z
**Student said:** "proceed"
**Done:** Archived Phase 10 docs to `guide-history/phase-10/` (read-only), cleaned stale Phase 10 docs from `guide-docs/`, created fresh Phase 11 `guide-state.md` and `audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-29T19:05:21Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read answered questions (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R5 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-29T19:06:11Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD FastAPI CORS + `create-next-app` scaffold + `lib/` helpers with `node --test`; Unit 2: shared UI, all 8 Next.js pages, `npm run build`, `pytest`, test report, and Vercel deployment handoff). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-29T19:06:50Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 10 checkbox steps covering TDD (`tests/test_cors.py` + `frontend/tests/helpers.test.mjs`), FastAPI `CORSMiddleware`, `create-next-app`, `frontend/src/lib/`, shared UI, all 8 Next.js pages, production build, test report, and Vercel deployment handoff. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code or scaffolding `frontend/`.

## Build — Started, 2026-12-29T19:07:38Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_cors.py` and ran bare `pytest` for the backend TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Push for Vercel Deploy, 2026-12-29T19:23:42Z
**Student said:** "push phase 11 — commit message: phase 11: Next.js frontend and CORS"
**Done:** Verified `67 passed, 1 warning` (`pytest`), `5/5` (`node --test`), `next build` green (all 8 routes generated), and empty `localhost` grep. Staged Phase 11 files + `guide-history/phase-10/`, ran secret key check on staged files, committed with `phase 11: Next.js frontend and CORS`, and pushed `main` to `origin/main` so Render and Vercel can deploy.
**Decision:** Waiting for student's live Vercel URL and end-to-end verification before Stage 7 (Finish).

## Build — Live Vercel Verified, 2026-12-29T20:00:27Z
**Student said:** "https://job-market-intelligence-lyart.vercel.app/"
**Done:** Verified all key live Vercel routes return `200` (`/`, `/for-you`, `/search`, `/upload`, `/profile`) and live Render `/stats` returns `HTTP/1.1 200 OK` with `access-control-allow-origin: https://job-market-intelligence-lyart.vercel.app`. Added the live URL to `README.md` and updated `test-report.md`, `code-generation-plan.md`, and `guide-state.md`.
**Decision:** Waiting for student's manual browser end-to-end walkthrough and Finish commit approval.

## Finish, 2026-12-29T20:09:31Z
**Student said:** "checked and approved — commit message: phase 11: add live Vercel URL and finish notes"
**Done:** Live end-to-end walkthrough approved on `https://job-market-intelligence-lyart.vercel.app/` (sign up → upload → `/for-you` filters → `/jobs/[id]` → Apply new tab → **Delete now**). Updated `README.md` with the live URL, `guide-state.md` to Stage 7 complete, and staged the 5 modified files for commit `phase 11: add live Vercel URL and finish notes`.
**Decision:** Phase 11 approved and ready to commit.
**Retrospective — What went well:** Pairing `node --test` pure helper tests with `tests/test_cors.py` kept TDD fast with zero extra test dependencies, and catching `usePathname()`/`useParams()` `<Suspense>` boundaries during `next build` prevented a broken Vercel deployment.
**Retrospective — What to change next phase:** Check Next.js `frontend/.gitignore` rules like `.env*` before staging and consider adding a saved-jobs bookmark flow or browser E2E smoke test next phase.
