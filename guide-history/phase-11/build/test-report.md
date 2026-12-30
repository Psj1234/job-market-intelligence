# Test Report — Phase 11 (v2, Phase 5: Next.js Frontend & Vercel Deployment)

## 1. Backend CORS — TDD Red & Green

### Red (`.\.venv\Scripts\pytest.exe`, exit code `1`)
```text
tests\test_cors.py F                                                     [ 25%]
>           assert local_preflight.status_code == 200
E           assert 405 == 200
E            +  where 405 = <Response [405 Method Not Allowed]>.status_code

tests\test_cors.py:33: AssertionError
================== 1 failed, 66 passed, 1 warning in 15.13s ===================
```

### Green (`.\.venv\Scripts\pytest.exe -v`, exit code `0`)
```text
tests/test_cors.py::test_cors_allows_local_and_vercel_origins_and_blocks_unknown PASSED [ 25%]
...
======================== 67 passed, 1 warning in 9.04s ========================
```

All 11 earlier backend test files were untouched (`git diff --name-only` returned empty).

## 2. Frontend Helpers — TDD Red & Green

### Red (`node --test frontend/tests/helpers.test.mjs`, exit code `1`)
```text
# Error [ERR_MODULE_NOT_FOUND]: Cannot find module 'D:\\vs\\projects\\job-market-intelligence\\frontend\\src\\lib\\helpers.mjs' imported from D:\\vs\\projects\\job-market-intelligence\\frontend\\tests\\helpers.test.mjs
# tests 1
# pass 0
# fail 1
```

### Green (`node --test frontend/tests/helpers.test.mjs`, exit code `0`)
```text
ok 1 - buildQueryString omits empty values and encodes parameters
ok 2 - buildApplyUrl strips trailing slash and builds /go/{id}
ok 3 - formatUtcTimestamp formats ISO dates in UTC and handles null
ok 4 - getMatchTone returns accessible label and tone by match score
ok 5 - authHeader returns Bearer header only when token exists
# tests 5
# suites 0
# pass 5
# fail 0
# duration_ms 232.5298
```

## 3. Next.js Production Build (`npm --prefix frontend run build`, exit code `0`)

```text
▲ Next.js 16.5.3 (Turbopack)
✓ Compiled successfully in 2.3s
  Running TypeScript ...
  Finished TypeScript in 4.6s ...
✓ Generating static pages using 11 workers (11/11) in 1561ms

Route (app)
┌ ○ /
├ ○ /_not-found
├ ○ /for-you
├   /jobs/[id]
│ └ ◐ /jobs/[id]
├ ○ /login
├ ○ /profile
├ ○ /search
├ ○ /signup
└ ○ /upload
```

*(Note: initial build flagged `usePathname()` / `useParams()` outside `<Suspense>` under Next.js 16 Cache Components; wrapped `<Navbar />` and `JobDetailContent` in `<Suspense>` and rebuilt cleanly.)*

## 4. `localhost` Check

Command: `git grep -n "localhost" -- src/ tests/ .env.example frontend/src frontend/tests frontend/.env.example` returned no matches (exit code `1`).

## 5. Live Vercel & Render CORS Verification

- Public Vercel URL: `https://job-market-intelligence-lyart.vercel.app/`

```text
VERCEL_ROOT=200
VERCEL_FOR_YOU=200
VERCEL_SEARCH=200
VERCEL_UPLOAD=200
VERCEL_PROFILE=200

HTTP/1.1 200 OK
access-control-allow-origin: https://job-market-intelligence-lyart.vercel.app
```

Waiting for student's manual end-to-end walkthrough in the browser (sign up → upload → `/for-you` filters → `/jobs/[id]` → Apply new tab → **Delete now**) before Stage 7 Finish.
