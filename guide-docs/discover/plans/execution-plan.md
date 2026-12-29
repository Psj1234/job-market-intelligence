# Execution Plan — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

## Unit 1: FastAPI CORS + Next.js scaffold & shared helpers (TDD)
Files to add or change, in order:
1. **`tests/test_cors.py`** (new, TDD Red): verifies `OPTIONS` preflight and `GET /stats` allow `http://127.0.0.1:3000` and `https://my-app.vercel.app`, and reject `https://evil.example.com`.
2. **`src/config.py`** & **`.env.example`**: add `CORS_ORIGINS` (default `http://127.0.0.1:3000`) and `CORS_ORIGIN_REGEX` (default `^https://.*\.vercel\.app$`).
3. **`src/api/main.py`**: wire `CORSMiddleware` using `CORS_ORIGINS` / `CORS_ORIGIN_REGEX`, explicit methods (`GET`, `POST`, `DELETE`, `OPTIONS`) and headers (`Authorization`, `Content-Type`).
4. **`frontend/` scaffold**: run `npx create-next-app@latest frontend --ts --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm --yes` and add `frontend/.env.example` (`NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`).
5. **`frontend/tests/helpers.test.mjs`** (new, TDD Red): `node --test` tests for `buildQueryString`, `buildApplyUrl`, `formatUtcTimestamp`, `getMatchTone`, and `authHeader`.
6. **`frontend/src/lib/`**: `constants.ts` (8 categories, job types), `helpers.ts` (pure TS/JS-compatible helpers tested by `node --test`), `auth.ts` (`localStorage` JWT helpers + auth change event), `api.ts` (typed fetch wrapper with Bearer header, `401` token clearing, and 2.5s cold-start callback), `types.ts` (API response types).

## Unit 2: All 8 Next.js pages, build verification & Vercel deployment
1. **`frontend/src/app/globals.css`** & **`layout.tsx`**: clean light editorial/product theme (`Inter` font, off-white canvas, white cards, slate ink, deep teal accent).
2. **Shared UI components (`frontend/src/components/`)**: `Navbar.tsx`, `ColdStartBanner.tsx`, `MatchBadge.tsx`, `SkillChips.tsx`, `FilterBar.tsx`.
3. **All 8 App Router pages (`frontend/src/app/`)**:
   - `/` (`page.tsx`) — landing page with live `/stats` summary & `last_ingest_at`
   - `/login` (`login/page.tsx`)
   - `/signup` (`signup/page.tsx`)
   - `/upload` (`upload/page.tsx`) — PDF upload + 10/30-day retention selector + blank-PDF hint
   - `/for-you` (`for-you/page.tsx`) — `/match` feed + category/location/job_type filters + `last_ingest_at`
   - `/jobs/[id]` (`jobs/[id]/page.tsx`) — full job detail + Apply button (`<a target="_blank" rel="noopener noreferrer">` → `/go/[id]`)
   - `/search` (`search/page.tsx`) — public keyword search + filters
   - `/profile` (`profile/page.tsx`) — skills, filename, expiry date, **Delete now** button
4. Run `node --test frontend/tests/helpers.test.mjs`, `npm run build` inside `frontend/`, and bare `.\.venv\Scripts\pytest.exe -v`.
5. Update `README.md` with the frontend local run section (and Vercel URL once deployed). Write `guide-docs/build/test-report.md` quoting every real red/green/build output.
6. Stop so the student can push Phases 7–11 to GitHub (setting `JWT_SECRET` on Render) and deploy `frontend/` on Vercel with Root Directory = `frontend` and `NEXT_PUBLIC_API_URL=https://job-market-intelligence-zqzz.onrender.com`, then verify the live Vercel URL end to end before Finish.

## What we will NOT do
- Do not add secrets (`JWT_SECRET`, `DATABASE_URL`, `RAPIDAPI_KEY`) to `frontend/`.
- Do not use wildcard CORS `*` or `localhost`.
- Do not push to GitHub or touch existing Phase 0–10 backend test files unless asked.
- Do not add extra features beyond the 8 required pages (e.g., no saved-jobs list, email alerts, or dark-mode toggle).
