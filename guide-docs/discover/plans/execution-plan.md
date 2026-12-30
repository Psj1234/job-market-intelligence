# Execution Plan — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

## Unit 1: Cache helper, `/health`, rate limiting & invalidation hooks (TDD)
Files to add or change, in order:
1. **`tests/test_cache_health_ratelimit.py`** (new, TDD Red):
   - Fake in-memory Redis fixture implementing `get`, `setex`, `incr`, `ping`, and an erroring variant raising `RedisError`.
   - `test_search_caches_hit_miss_and_invalidates_on_version_bump`: first `/search` returns `X-Cache: MISS` (DB hit = 1), second identical call returns `X-Cache: HIT` (DB hit still = 1), `bump_cache_version()` causes the next call to return `X-Cache: MISS` (DB hit = 2).
   - `test_match_caches_per_user_and_invalidates_on_user_version_bump`: keys separate users and params; `bump_user_cache_version(user_id)` invalidates only that user's `/match`.
   - `test_cache_disabled_or_error_falls_back_gracefully`: `None` client and `RedisError` return `X-Cache: BYPASS` and `200` without crashing.
   - `test_health_reports_db_and_cache_status`: DB ok + cache ok (`200`), DB ok + cache disabled (`200`), DB ok + cache error (`200`), DB error (`503`).
   - `test_rate_limit_returns_429_after_threshold`: exceeds `60/minute` on `/stats` and confirms `429` returned with `Retry-After`.
   - `test_cors_exposes_x_cache_and_retry_after`: verifies `access-control-expose-headers` includes `X-Cache` and `Retry-After`.
2. **`requirements.txt`** & `.venv` install: add `redis` and `slowapi`.
3. **`.env.example`** & **`src/config.py`**: add blank `REDIS_URL=` to `.env.example` and expose `REDIS_URL = os.getenv("REDIS_URL") or None` in `src/config.py`.
4. **`src/api/cache.py`** (new): `CACHE_TTL_SECONDS = 300`, `GLOBAL_VERSION_KEY = "jmi:cache_version"`, `get_redis_client()`, `cache_health_status()`, `get_cache_version()`, `get_user_cache_version()`, `bump_cache_version()`, `bump_user_cache_version()`, `make_search_cache_key()`, `make_match_cache_key()`, `get_cached_json()`, `set_cached_json()`.
5. **`src/api/main.py`**:
   - Wire `slowapi` `Limiter(key_func=get_remote_address, default_limits=[])` + `RateLimitExceeded` handler returning `429` with `Retry-After`.
   - Apply `@limiter.limit("60/minute")` to `/search`, `/skills`, `/stats`, `/jobs/{job_id}`, and `/analytics/applies` (adding `request: Request, response: Response` where needed).
   - Add `expose_headers=["X-Cache", "Retry-After"]` to `CORSMiddleware`.
   - Add `GET /health` checking Postgres (`SELECT 1`) and cache status (`ok` / `disabled` / `error`).
   - Cache `/search` and `/match` with `TTL = 300s` and `X-Cache: HIT | MISS | BYPASS` header.
   - Call `bump_user_cache_version(current_user.id)` on `POST /profile/resume` and `DELETE /profile/resume`.
6. **Ingestion invalidation hooks**: call `bump_cache_version()` at the end of `src/ingest/run_ingest.py`, `src/ingest/freehire.py`, and `src/transform/run_skills.py` (never fails the run if Redis is unset or unreachable).

## Unit 2: Live verification & test report
1. Run bare `.\.venv\Scripts\pytest.exe -v` (confirm all 73+ tests green and all 12 prior test files untouched).
2. Run a live verification script against `http://127.0.0.1:8000` (with hosted Postgres + hosted `REDIS_URL` if set in `.env`):
   - `GET /health` → `200` with `database: ok` and `cache` status.
   - Two identical `GET /search?q=sql&limit=3` calls → show `X-Cache: MISS` then `X-Cache: HIT` (and timings).
   - Call `bump_cache_version()` → third `GET /search?q=sql&limit=3` shows `X-Cache: MISS` (proving invalidation clears cache).
   - Hit `GET /stats` 61 times → show `200` then `429` (proving rate limit works).
3. Check for `localhost` references and write `guide-docs/build/test-report.md` quoting every real output (red, green, live `/health`, `MISS`/`HIT`/invalidated `MISS`, and `429`).

## What we will NOT do
- Do not add a Redis container to `docker-compose.yml`.
- Do not add a load balancer or multiple API instances.
- Do not change JSON response shapes of `/search`, `/match`, `/skills`, `/stats`, `/jobs/{id}`, or `/analytics/applies`.
- Do not open, print, log, or commit `.env` or `REDIS_URL`; never use `localhost`.
