# Requirement Verification Questions — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

Please fill in `[Answer]:` under each question (e.g. `A`, `B`, or your own note).

## Assumptions I am making
1. `REDIS_URL` is added blank to `.env.example` and read in `src/config.py` (never modifying or printing `.env`). No Redis service is added to `docker-compose.yml`.
2. We use `redis` (TCP `rediss://` / `redis://`, not Upstash REST) with `CACHE_TTL_SECONDS = 300`, keeping cache keys deterministic (`jmi:v{global_ver}:search:...` and `jmi:v{global_ver}:u{user_id}:uv{user_ver}:match:...`).
3. If `REDIS_URL` is unset, the API runs cleanly without caching (`cache: "disabled"` on `/health`) and never crashes.
4. No load balancer or extra API instances are added — single FastAPI service on Render.
5. `pytest` uses a fake in-memory Redis object (no live Redis required for unit tests), and live verification tests against your hosted `REDIS_URL` (if set in `.env`) using `127.0.0.1:8000` (never `localhost`).
6. Existing Next.js frontend and backend response JSON shapes stay unchanged so Vercel keeps working with zero breaking changes.

---

## Q1. How should cache hits vs misses be visible as evidence?
- **A (Recommended):** Add an `X-Cache` HTTP response header (`HIT`, `MISS`, or `BYPASS`) on `/search` and `/match`. *(Recommended because it gives crystal-clear HTTP evidence of caching without breaking the JSON list shape the Next.js frontend expects.)*
- **B:** Wrap JSON responses in `{"cached": true, "data": [...]}` (breaks existing frontend & `tests/test_api.py`).
- **C:** Print cache hit/miss lines to server stdout only.
- **D:** Add a separate `/cache/stats` endpoint.
- **Other (please describe):**

[Answer]: A

---

## Q2. Which events should invalidate the cache?
- **A (Recommended):** Bump global `jmi:cache_version` after ingestion runs (`run_ingest.py`, `freehire.py`, `run_skills.py`), **and** bump per-user `jmi:user_version:{user_id}` when that user uploads or deletes a resume so `/match` updates immediately. *(Recommended because ingestion refreshes everyone's results while resume changes refresh only that user's matches without wiping other users' cache.)*
- **B:** Bump global `jmi:cache_version` after ingestion runs only (resume changes wait up to 300s).
- **C:** Call `FLUSHDB` after every ingestion run.
- **D:** Delete keys via `SCAN` pattern matching after every run.
- **Other (please describe):**

[Answer]: A

---

## Q3. What rate-limit threshold and storage should `slowapi` use?
- **A (Recommended):** `60/minute` per client IP on the public read endpoints (`/search`, `/skills`, `/stats`, `/jobs/{id}`, `/analytics/applies`) using `slowapi`'s default in-memory storage (returns `429 Too Many Requests`). *(Recommended because we run one API instance, and `60/minute` is generous for normal browsing while stopping runaway scripts without eating hosted Redis command quota.)*
- **B:** `30/minute` per client IP using in-memory storage.
- **C:** `10/minute` per client IP using in-memory storage.
- **D:** `60/minute` per client IP backed by Redis (`REDIS_URL`).
- **Other (please describe):**

[Answer]: A

---

## Q4. What should `GET /health` return when Postgres is up/down or Redis is disabled/down?
- **A (Recommended):** Return `200 OK` with `{"status": "ok", "database": "ok", "cache": "ok" | "disabled" | "error"}` whenever Postgres answers (`SELECT 1`), and `503 Service Unavailable` with `"database": "error"` if Postgres fails. *(Recommended because a missing or temporarily down cache shouldn't take the whole API out of service when Postgres is healthy.)*
- **B:** Return `503` whenever **either** Postgres or Redis fails.
- **C:** Return `200 OK` always, even when Postgres is down.
- **D:** Return plain text `"ok"` instead of JSON.
- **Other (please describe):**

[Answer]: A

---

## Q5. How should the cache behave if Redis is unreachable or times out at runtime?
- **A (Recommended):** Use short `2s` connect/socket timeouts, catch `RedisError`, log a brief warning (never logging `REDIS_URL`), and fall back to Postgres with `X-Cache: BYPASS`. *(Recommended because the cache should speed up reads, never turn a transient Redis blip into a `500` outage.)*
- **B:** Raise `500 Internal Server Error` if Redis fails when `REDIS_URL` is configured.
- **C:** Retry 3 times with backoff before falling back.
- **D:** Disable caching permanently until restart after the first error.
- **Other (please describe):**

[Answer]: A

---

## Q6. Should `CORSMiddleware` expose the `X-Cache` header to browsers?
- **A (Recommended):** Yes — add `expose_headers=["X-Cache", "Retry-After"]` to `CORSMiddleware`. *(Recommended because browser apps and DevTools can inspect cache hits and rate-limit retry delays cross-origin from Vercel.)*
- **B:** Leave `expose_headers` unset.
- **Other (please describe):**

[Answer]: A
