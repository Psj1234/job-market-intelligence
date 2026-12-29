# Requirement Verification Questions — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

Please fill in `[Answer]:` under each question (e.g. `A`, `B`, or your own note).

## Assumptions I am making
1. `frontend/` is scaffolded with `create-next-app` using App Router, TypeScript, Tailwind CSS, and `npm` (Node `v22.22.0` / npm `10.9.4` are already installed).
2. `frontend/.env.example` documents `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` (never `localhost`); production on Vercel points to `https://job-market-intelligence-zqzz.onrender.com`.
3. All 8 required routes will be built: `/`, `/login`, `/signup`, `/upload`, `/for-you`, `/jobs/[id]`, `/search`, and `/profile`, plus a shared top navigation bar showing login state.
4. `Apply` on `/jobs/[id]` (and `/for-you`) is an `<a href="${API_URL}/go/${job_id}" target="_blank" rel="noopener noreferrer">` link so clicks are logged in `apply_clicks` and open the source posting in a new tab.
5. Note on deployment: local commits from Phases 7–10 (`5d1a98f`..`8a4fcf3`) must be pushed to GitHub (and `JWT_SECRET` set on Render) before the live Vercel app can reach the v2 endpoints; I will ask before pushing.
6. Backend `pytest` remains green (`66+` tests) and we will add a CORS test before wiring `CORSMiddleware`.

---

## Q1. Where should the Next.js app store the JWT token?
- **A (Recommended):** `localStorage` wrapped in a small `frontend/src/lib/auth.ts` helper, attached as `Authorization: Bearer <token>` on API calls. *(Recommended because it works simply with our cross-origin FastAPI backend on Render without adding Next.js proxy API routes; we'll clear it cleanly on logout and `401`.)*
- **B:** Standard (non-HttpOnly) browser cookie via `document.cookie`.
- **C:** HttpOnly cookie via Next.js server Route Handlers acting as an API proxy.
- **D:** In-memory React state only (signed out on every page refresh).
- **Other (please describe):**

[Answer]: A

---

## Q2. How should CORS be configured on FastAPI?
- **A (Recommended):** Read comma-separated `CORS_ORIGINS` from env (defaulting to `http://127.0.0.1:3000`) plus optional `CORS_ORIGIN_REGEX` (defaulting to `^https://.*\.vercel\.app$`), with explicit allowed methods/headers and no wildcard `*`. *(Recommended because it works cleanly for local dev and Vercel preview/production URLs without opening the API to every domain.)*
- **B:** Allow wildcard `allow_origins=["*"]`.
- **C:** Hardcode only `http://127.0.0.1:3000` and one exact Vercel URL once deployed.
- **D:** Use a Next.js rewrite proxy in `next.config.ts` instead of enabling FastAPI CORS.
- **Other (please describe):**

[Answer]: A

---

## Q3. What visual style should the Next.js app use?
- **A (Recommended):** Clean light editorial/product theme — off-white canvas, crisp white cards with subtle borders, dark slate text, deep teal primary accent, emerald/amber match-percentage badges, and clean sans-serif typography (`Inter` via `next/font/google`). *(Recommended because light, high-contrast cards make job descriptions, missing-skill chips, and match scores easy to scan on both desktop and mobile.)*
- **B:** Dark-mode SaaS dashboard theme (charcoal background, glowing accents).
- **C:** Minimal monochrome black-and-white wireframe theme.
- **D:** Vibrant gradient marketing-style layout.
- **Other (please describe):**

[Answer]: A

---

## Q4. How should filters on `/for-you` and `/search` populate their options?
- **A (Recommended):** Use a curated dropdown of our 8 top-level categories (`All`, `data_analytics`, `software_engineering`, `marketing`, `sales`, `finance`, `hr`, `design`, `operations`), a free-text `location` input, and a `job_type` select (`All`, `Full-time`, `Part-time`, `Internship`, `Contractor`). *(Recommended because it needs zero extra backend endpoints and stays directly aligned with `src/ingest/categories.py`.)*
- **B:** Pure free-text inputs for category, location, and job type.
- **C:** Add a new backend `GET /filters` endpoint that queries `DISTINCT` values from `raw_jobs`.
- **D:** Category filter only (skip location and job type selects).
- **Other (please describe):**

[Answer]: A

---

## Q5. How should we show the last pipeline run and handle the Render cold start?
- **A (Recommended):** Fetch `GET /stats` on `/` and `/for-you` to display `last_ingest_at` formatted in UTC, and show a friendly loading banner whenever any API request takes longer than 2.5 seconds (`"Waking up the free-tier API — this can take 20–50 seconds on the first request."`). *(Recommended because `/stats` already exists with `last_ingest_at`, so both features work with zero backend changes.)*
- **B:** Add a new backend `GET /pipeline/last-run` endpoint reading `ingest_runs`.
- **C:** Show a plain `"Loading..."` spinner without a cold-start explanation.
- **D:** Omit last pipeline run and show cold-start text immediately on every load.
- **Other (please describe):**

[Answer]: A

---

## Q6. What automated tests should we write for the frontend (TDD)?
- **A (Recommended):** FastAPI `pytest` test for CORS headers (`tests/test_cors.py`) **plus** Node's built-in test runner (`node --test` on `frontend/src/lib/` pure helpers: URL builder, auth header helper, cold-start/date formatting, query-string builder) and `npm run build` TypeScript check. *(Recommended because `node --test` needs zero extra test packages, runs in milliseconds, and cleanly covers red-then-green TDD alongside `pytest`.)*
- **B:** Install Vitest + React Testing Library for component tests.
- **C:** Install Playwright for full browser E2E tests.
- **D:** Backend `pytest` CORS test only, no frontend unit tests.
- **Other (please describe):**

[Answer]: A
