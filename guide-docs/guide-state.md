# G.U.I.D.E. State — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

- **Current phase:** v2, Phase 5 of 7 (project phase 11) — Next.js App Router frontend in `frontend/` (auth, upload, for-you, job detail, search, profile), FastAPI CORS, and Vercel deployment
- **Current stage:** 6. Code and test run (Build) — code, tests (`67` pytest + `5` node tests), and production build complete; waiting for GitHub push, Render `JWT_SECRET`, and Vercel deploy URL
- **Next stage:** 7. Finish (Deploy) — verify live Vercel URL end to end, update README with live link, audit retrospective, and commit when requested

## Stages completed
- [x] 1. Start (2026-12-29T18:58:51Z) — repo checked at `8a4fcf3`, Phase 10 archived to `guide-history/phase-10/`
- [x] 2. Requirements (Discover) — approved (2026-12-29T19:06:11Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-29T19:06:50Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-29T19:07:38Z)
- [ ] 6. Code and test run (Build) — Steps 1–9 done (`67 passed`, `5/5` node tests, `next build` green); waiting for Vercel deploy & live check
- [ ] 7. Finish (Deploy)

## Decisions recorded
- Q1: A (`localStorage` + `Authorization: Bearer` helper)
- Q2: A (`CORS_ORIGINS` env defaulting to `http://127.0.0.1:3000` + `CORS_ORIGIN_REGEX` defaulting to `^https://.*\.vercel\.app$`)
- Q3: A (clean light editorial/product theme with deep teal accent and `Inter` font)
- Q4: A (curated 8-category select + free-text location + `job_type` select)
- Q5: A (`GET /stats` `last_ingest_at` + 2.5s Render cold-start banner)
- Q6: A (`tests/test_cors.py` via `pytest` + `node --test` on `frontend/src/lib/` + `npm run build`)
