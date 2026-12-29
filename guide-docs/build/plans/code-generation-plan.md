# Code Generation Plan — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green).

## Unit 1: FastAPI CORS + Next.js scaffold & shared helpers (TDD)
- [x] **Step 1 (TDD — Red, backend):** Create `tests/test_cors.py` testing preflight `OPTIONS` / `GET /stats` allow `http://127.0.0.1:3000` and `https://my-app.vercel.app`, and disallow `https://evil.example.com`. Run bare `.\.venv\Scripts\pytest.exe` and quote the real failing output.
- [x] **Step 2:** Add `CORS_ORIGINS` and `CORS_ORIGIN_REGEX` to `.env.example` and `src/config.py`, and add `CORSMiddleware` to `src/api/main.py` (no wildcard `*`).
- [x] **Step 3 (TDD — Green, backend):** Re-run bare `.\.venv\Scripts\pytest.exe -v` and confirm all backend tests pass.
- [x] **Step 4:** Scaffold `frontend/` with `npx create-next-app@latest frontend --ts --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm --yes` and add `frontend/.env.example` (`NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`).
- [x] **Step 5 (TDD — Red, frontend):** Create `frontend/tests/helpers.test.mjs` testing `buildQueryString`, `buildApplyUrl`, `formatUtcTimestamp`, `getMatchTone`, and `authHeader`. Run `node --test frontend/tests/helpers.test.mjs` and quote the real failing output.
- [x] **Step 6:** Read `modern-web-guidance` skill (per instructions for HTML/CSS/client JS), then implement `frontend/src/lib/` (`constants.ts`, `helpers.mjs`/`helpers.ts`, `types.ts`, `auth.ts`, `api.ts`). Re-run `node --test frontend/tests/helpers.test.mjs` (TDD — Green).

## Unit 2: UI components, all 8 pages, production build & deployment handoff
- [x] **Step 7:** Update `frontend/src/app/globals.css` and `layout.tsx` (clean light editorial/product theme, `Inter` font, off-white canvas, deep teal accent), and create shared components in `frontend/src/components/` (`Navbar.tsx`, `ColdStartBanner.tsx`, `MatchBadge.tsx`, `SkillChips.tsx`, `FilterBar.tsx`).
- [x] **Step 8:** Build all 8 Next.js App Router pages: `/`, `/login`, `/signup`, `/upload`, `/for-you`, `/jobs/[id]`, `/search`, and `/profile`.
- [x] **Step 9:** Run `npm run build` in `frontend/`, re-run `node --test frontend/tests/helpers.test.mjs` and bare `.\.venv\Scripts\pytest.exe -v`, check for `localhost` references, and update `README.md` with frontend instructions.
- [ ] **Step 10:** Write `guide-docs/build/test-report.md` quoting every real red/green/build output, then pause for pushing Phases 7–11 to GitHub (setting `JWT_SECRET` on Render) and deploying `frontend/` on Vercel (Root Directory = `frontend`, `NEXT_PUBLIC_API_URL=https://job-market-intelligence-zqzz.onrender.com`) so we can verify the live Vercel URL end to end before Finish.

## Success criteria mapped to steps
1. Public Vercel URL opens; sign up → upload → "For you" feed → job detail → Apply opens source link in a new tab → **Step 8, Step 9, Step 10**
2. Filters change the feed; Delete now asks for a new resume → **Step 8, Step 10**
3. Backend `pytest` still passes → **Step 3, Step 9**
4. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 3, Step 5, Step 6, Step 10**
