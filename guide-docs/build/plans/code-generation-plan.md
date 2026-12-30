# Code Generation Plan — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Cache helper, `/health`, rate limiting & invalidation hooks (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_cache_health_ratelimit.py` testing:
  - `/search` `X-Cache: MISS` → `HIT` (DB queried once) → `MISS` after `bump_cache_version()`
  - `/match` caches per user & query params; `bump_user_cache_version(user_id)` invalidates only that user
  - `REDIS_URL=None` and `RedisError` fall back gracefully with `X-Cache: BYPASS` and `200`
  - `GET /health`: DB ok + cache ok (`200`), DB ok + cache disabled (`200`), DB ok + cache error (`200`), DB error (`503`)
  - Rate limit (`slowapi` `60/minute` per IP) returns `429` with `Retry-After` after threshold
  - `CORSMiddleware` exposes `X-Cache` and `Retry-After`
  Run bare `.\.venv\Scripts\pytest.exe` and quote the real failing output.
- [x] **Step 2:** Add `redis` and `slowapi` to `requirements.txt` and install them into `.venv`.
- [x] **Step 3:** Add blank `REDIS_URL=` to `.env.example` and expose `REDIS_URL = os.getenv("REDIS_URL") or None` in `src/config.py`.
- [x] **Step 4:** Create `src/api/cache.py` (`CACHE_TTL_SECONDS = 300`, `2s` timeouts, graceful fallback, version keys, key builders, JSON get/set helpers).
- [x] **Step 5:** Update `src/api/main.py` adding `slowapi` limiter (`60/minute` on public read routes + `429` handler), `expose_headers=["X-Cache", "Retry-After"]` on CORS, `GET /health`, caching on `/search` & `/match`, and per-user version bump on resume upload/delete.
- [x] **Step 6:** Wire `bump_cache_version()` into the end of `src/ingest/run_ingest.py`, `src/ingest/freehire.py`, and `src/transform/run_skills.py` (never fails a run if Redis is unset or unreachable).
- [x] **Step 7 (TDD — Green):** Run bare `.\.venv\Scripts\pytest.exe -v` and confirm all tests pass (all 12 prior test files untouched).

## Unit 2: Live verification & test report
- [x] **Step 8:** Check `bool(src.config.REDIS_URL)` (never printing the value!). Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command and verify:
  - `GET /health` (`200`, DB + cache status)
  - Two identical `GET /search?q=sql&limit=3` calls (`X-Cache: MISS` → `X-Cache: HIT`, with timings)
  - Call `bump_cache_version()` → third `GET /search?q=sql&limit=3` (`X-Cache: MISS`)
  - Hit `GET /stats` past `60/minute` → confirm `429`
  - Stop server cleanly.
- [x] **Step 9:** Check for `localhost` references and write `guide-docs/build/test-report.md` quoting every real output.

## Success criteria mapped to steps
1. Second identical `/match` or `/search` call served from cache & cleared after ingest run → **Step 7, Step 8**
2. `/health` returns `200` with database & cache status → **Step 7, Step 8**
3. Rate limit returns `429` after threshold → **Step 7, Step 8**
4. `pytest` passes → **Step 7**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 7, Step 9**
