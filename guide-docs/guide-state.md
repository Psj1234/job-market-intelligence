# G.U.I.D.E. State — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

- **Current phase:** v2, Phase 6 of 7 (project phase 12) — Hosted Redis cache (`rediss://`) for `/match` and `/search` with version-key invalidation, `GET /health`, and per-IP `slowapi` rate limiting
- **Current stage:** 7. Finish (Deploy) — complete, committed with `phase 12: Redis cache, health check and rate limiting`
- **Next stage:** Phase 13 (v2, Phase 7 — final phase) when started by the student

## Stages completed
- [x] 1. Start (2026-12-30T17:47:07Z) — repo checked at `fcd0f93`, Phase 11 archived to `guide-history/phase-11/`
- [x] 2. Requirements (Discover) — approved (2026-12-30T18:18:37Z)
- [x] 3. User stories (not requested for this phase)
- [x] 4. Execution plan (Discover) — approved (2026-12-30T18:20:34Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-30T18:23:01Z)
- [x] 6. Code and test run (Build) — all 9 steps + lazy-DB cache follow-up done (`74` tests passing, live `MISS 640.5 ms → HIT 102.0 ms`, `/health` `200`, rate limit `429` verified)
- [x] 7. Finish (Deploy) — audit entry with two-line retrospective written (2026-12-30T19:12:43Z)

## Decisions recorded
- Q1: A (`X-Cache: HIT | MISS | BYPASS` header)
- Q2: A (bump global `jmi:cache_version` after ingest/skills runs + per-user `jmi:user_version:{user_id}` on resume upload/delete)
- Q3: A (`60/minute` per IP in-memory via `slowapi`)
- Q4: A (`200` on `/health` when Postgres answers even if cache disabled/error; `503` if Postgres fails)
- Q5: A (`2s` timeout + catch `RedisError` + fallback with `X-Cache: BYPASS`)
- Q6: A (`expose_headers=["X-Cache", "Retry-After"]` on `CORSMiddleware`)
