# Requirements — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

## Goal
Ship a clean, responsive Next.js product UI in `frontend/` backed by our FastAPI endpoints (with CORS enabled), covering the full sign-up → upload → match → apply → delete flow, and deploy it on Vercel with Root Directory = `frontend`.

## Functional Requirements (each tested once)

- **R1 — FastAPI CORS (`src/config.py`, `src/api/main.py`):** Configure `CORSMiddleware` reading comma-separated `CORS_ORIGINS` (default `http://127.0.0.1:3000`) and `CORS_ORIGIN_REGEX` (default `^https://.*\.vercel\.app$`), explicit methods/headers, no wildcard `*`.
  - *Test:* `tests/test_cors.py` verifies preflight `OPTIONS` / `GET` allow `http://127.0.0.1:3000` and `https://example-app.vercel.app`, and do not allow arbitrary unrelated origins.
- **R2 — Shared API/auth/format helpers (`frontend/src/lib/`):** Read `NEXT_PUBLIC_API_URL` (default `http://127.0.0.1:8000` in `.env.example`), store JWT in `localStorage`, attach `Authorization: Bearer <token>`, build query strings cleanly, format `last_ingest_at` / expiry dates in UTC, and build `/go/{job_id}` URLs.
  - *Test:* Node built-in test runner (`node --test`) covers URL builder, auth header helper, query builder, date formatter, and match-badge helper (red before code, green after).
- **R3 — App scaffold & visual design (`frontend/`):** Next.js App Router, TypeScript, Tailwind CSS (`npm`), clean light editorial/product theme (off-white canvas, crisp white cards, slate ink, deep teal accent, emerald/amber match badges, `Inter` font), shared navbar showing login/logout state.
  - *Test:* `npm run build` succeeds with zero TypeScript or Next.js build errors.
- **R4 — All 8 pages:**
  - `/` landing (value prop, live `/stats` market summary + `last_ingest_at`, CTA buttons)
  - `/login` and `/signup` (JWT auth, clear error messages, redirect to `/upload` or `/for-you`)
  - `/upload` (PDF upload, `10` or `30`-day retention selector, scanned-PDF hint display)
  - `/for-you` (ranked `/match` feed, `category`/`location`/`job_type` filters, match % badges, matched/missing skill chips, last pipeline run)
  - `/jobs/[id]` (full detail, skills, salary, Apply link → `${API_URL}/go/${id}` with `target="_blank" rel="noopener noreferrer"`)
  - `/search` (public `/search` with keyword + `category`/`location`/`job_type` filters)
  - `/profile` (extracted skills, resume filename & expiry date, **Delete now** button calling `DELETE /profile/resume` and prompting to upload a new resume)
  - *Test:* Production build passes; live/local end-to-end walkthrough confirms signup → upload → filter feed → job detail → Apply new tab → Delete now.
- **R5 — Cold-start UX & deployment:** Show `"Waking up the free-tier API — this can take 20–50 seconds on the first request."` whenever an API call exceeds `2.5s`. Deploy `frontend/` on Vercel with Root Directory = `frontend` and `NEXT_PUBLIC_API_URL` pointing to Render.
  - *Test:* Public Vercel URL opens cleanly and completes the end-to-end flow once backend commits `5d1a98f`..`8a4fcf3` are pushed and `JWT_SECRET` is set on Render.

## Guardrails (what must never happen)
1. **No wildcard CORS `*` and no secrets in `frontend/`:** Only `NEXT_PUBLIC_API_URL` is public; never place `JWT_SECRET`, `DATABASE_URL`, or `RAPIDAPI_KEY` in `frontend/`.
2. **Never break backend tests or use `localhost`:** Keep all 66+ `pytest` tests green; always use `127.0.0.1` in config, `.env.example`, docs, and checks.
3. **No raw resume bytes or token logging:** Never print tokens to console or display raw PDF bytes.
