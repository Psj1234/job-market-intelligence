# Requirements — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

## Goal
Add hosted Redis caching (`rediss://`, TCP) for `/match` and `/search` with version-key invalidation, a `GET /health` check, and per-IP `slowapi` rate limiting — keeping one API service and zero breaking changes to the frontend or existing tests.

## Functional Requirements (each tested once)

- **R1 — `REDIS_URL` & graceful cache module (`src/config.py`, `src/api/cache.py`):** Expose `REDIS_URL = os.getenv("REDIS_URL") or None` (blank in `.env.example`; no Redis service in `docker-compose.yml`). Connect via `redis.Redis.from_url(..., decode_responses=True, socket_connect_timeout=2, socket_timeout=2)`. If unset or unreachable (`RedisError`), fall back cleanly to Postgres without crashing or logging `REDIS_URL`.
  - *Test:* Unit tests verify `REDIS_URL=None` returns `cache_status="disabled"` and `X-Cache: BYPASS`, and Redis errors fall back cleanly without crashing.
- **R2 — Versioned caching on `/search` & `/match` (TTL `300s`):** Cache JSON responses with `TTL = 300` seconds using keys containing global version `jmi:cache_version`, endpoint query params, and (for `/match`) `user_id` + per-user `jmi:user_version:{user_id}`. Set `X-Cache: HIT | MISS | BYPASS` header (exposed via CORS). Bump `jmi:cache_version` after ingestion/skills runs (`run_ingest.py`, `freehire.py`, `run_skills.py`); bump `jmi:user_version:{user_id}` on resume upload/delete.
  - *Test:* Unit tests with a fake in-memory Redis verify `MISS` → `HIT` (DB queried only once), separate keys per user/params, global version bump clears both `/search` and `/match`, and per-user version bump clears only that user's `/match`. Live run verifies against hosted Redis.
- **R3 — `GET /health`:** Checks Postgres (`SELECT 1`) and cache (`PING`). Returns `200 OK` with `{"status": "ok", "database": "ok", "cache": "ok" | "disabled" | "error"}` when Postgres answers, and `503` with `"database": "error"` when Postgres fails.
  - *Test:* `TestClient` tests cover DB ok + cache ok (`200`), DB ok + cache disabled (`200`), DB ok + cache error (`200`), and DB error (`503`).
- **R4 — Per-IP rate limiting (`slowapi`):** Limit public read endpoints (`/search`, `/skills`, `/stats`, `/jobs/{id}`, `/analytics/applies`) to `60/minute` per client IP using in-memory storage (single service). Return `429 Too Many Requests` (with `Retry-After` exposed via CORS) once exceeded.
  - *Test:* `TestClient` test hits `/stats` past the threshold and confirms `429` is returned.

## Guardrails (what must never happen)
1. **Never crash without Redis or log `REDIS_URL`:** Short `2s` timeouts, catch `RedisError`, never print or log connection strings.
2. **Never break JSON response shapes or existing tests:** Cache state lives in the `X-Cache` header; all 67 existing `pytest` tests stay green (reset limiter between tests if needed).
3. **Never add Redis to `docker-compose.yml` or add a load balancer / multiple instances.**
4. **Always use `127.0.0.1`, never `localhost`.**
