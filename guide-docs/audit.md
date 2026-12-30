# Audit Trail — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

## Start, 2026-12-30T17:47:07Z
**Student said:**
```text
<role>
Act as a careful Python engineer pairing with me. I am a student learning how a data pipeline goes from an API to a database to a dashboard, so explain your choices in plain words as you go.
</role>

<context>
Job Market Intelligence Platform — v2, phase 6 of 7 (project phase 12). Everything works: backend, frontend, accounts, matching.

There is no cache, no health check and no rate limiting.
</context>

<task>
Add Redis caching for the read endpoints, a `/health` endpoint, and rate limiting.
</task>

<rules>
- Redis cache for `/match` and `/search` (the key includes the query params and the user id where relevant; TTL 300 s; cleared after an ingestion run, e.g. by bumping a version key).
- Read `REDIS_URL` from `.env` through `src/config.py` — a hosted Redis (e.g. Upstash, free tier) is used for local and production alike; the same `REDIS_URL` is set on Render. Use the `rediss://` (TCP) URL, not the REST API. If `REDIS_URL` is unset, the app runs without a cache (no crash). Do not add a Redis container to docker-compose.
- `GET /health` → database and cache status; returns 200 when the database answers.
- Rate limiting per IP on the public endpoints (e.g. slowapi); a 429 after the threshold.
- Do not add a load balancer or several API instances — keep one service.
- Work test-first (TDD): write the test (or data check) first, run it and show it failing, then write the code until it passes. Quote the failing output before the passing output.
</rules>

<success_criteria>
The phase is done when all of these are true, each shown with real output you have just printed:
1. A second identical `/match` or `/search` call is served from the cache (show the evidence), and the cache is cleared after an ingestion run.
2. `/health` returns 200 with the database and cache status.
3. The rate limit returns 429 after the threshold.
4. `pytest` passes.
5. The test report quotes each new test failing before the code and passing after it (red, then green).
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.agents/rules/guide-workflow.md`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This phase has one deliverable, the cache, health check and rate limiting; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Inspected repo at `fcd0f93 Added Vercel Web Analytics` (`guide-docs/guide-state.md`, `src/config.py`, `requirements.txt`, `.env.example`, `pip list`). Confirmed `REDIS_URL`, `redis`, `slowapi`, `/health`, and cache invalidation do not exist yet. Did not open `.env`.
**Decision:** Waiting for student go-ahead to archive Phase 11 notes and write Stage 2 verification questions.

## Requirements — Questions, 2026-12-30T17:47:41Z
**Student said:** "proceed"
**Done:** Archived Phase 11 docs to `guide-history/phase-11/` (read-only), cleaned stale Phase 11 docs from `guide-docs/`, created fresh Phase 12 `guide-state.md` and `audit.md`, and wrote `guide-docs/discover/requirements/requirement-verification-questions.md` with 6 questions and assumptions.
**Decision:** Waiting for student answers before writing `requirements.md`.

## Requirements — Drafted, 2026-12-30T18:11:23Z
**Student said:** "I have answered all the questions. Please continue."
**Done:** Read answered questions (Q1–Q6 all A; no conflicts). Wrote concise `guide-docs/discover/requirements/requirements.md` covering goal, R1–R4 with tests, and guardrails. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `requirements.md` before writing `execution-plan.md`.

## Execution Plan — Drafted, 2026-12-30T18:18:37Z
**Student said:** "approved"
**Done:** Recorded approval of `requirements.md`. Wrote `guide-docs/discover/plans/execution-plan.md` with two units of work (Unit 1: TDD tests, `redis`/`slowapi`, `src/api/cache.py`, `/health`, rate limiting, CORS expose headers, invalidation hooks; Unit 2: live `127.0.0.1:8000` verification against hosted Postgres/Redis and test report). Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `execution-plan.md` before moving to Stage 5 (Code generation plan).

## Code Generation Plan — Drafted, 2026-12-30T18:20:34Z
**Student said:** "approved"
**Done:** Recorded approval of `execution-plan.md`. Wrote `guide-docs/build/plans/code-generation-plan.md` with 9 checkbox steps covering TDD (`tests/test_cache_health_ratelimit.py` red then green), `redis`/`slowapi`, `REDIS_URL`, `src/api/cache.py`, `/health`, rate limiting, invalidation hooks, and live verification. Updated `guide-docs/guide-state.md`.
**Decision:** Waiting for student approval of `code-generation-plan.md` before writing any application code or installing packages.

## Build — Started, 2026-12-30T18:23:01Z
**Student said:** "approved"
**Done:** Recorded approval of `code-generation-plan.md`. Created `tests/test_cache_health_ratelimit.py` and ran bare `pytest` for the TDD red step.
**Decision:** All three planning docs approved; executing Stage 6 (Code and test run).

## Build — Follow-up (Lazy DB on Cache HIT), 2026-12-30T18:38:20Z
**Student said:**
```text
Follow-up on phase 12: the cached /search call still took 3.8 s (HIT) vs 4.2 s (MISS), so the cache barely helps. The cause is that Depends(get_db) opens a Postgres connection before the cache is consulted — a cache HIT still pays the remote-DB round trip.

Fix it: check the cache before resolving the DB dependency for /search and /match (e.g. make get_db lazy, or do the cache lookup in a dependency that runs before it), so a HIT returns without opening a Postgres connection. Keep the same X-Cache behaviour and the existing tests green, add a test for the new ordering, and re-run the live check to show the HIT time is now much lower than MISS. Then update the test report.
```
**Done:** Added `test_cache_hit_skips_db_connection_for_search_and_match` and ran `pytest` for the TDD red step before implementing lazy DB opening on `/search` and `/match`.
**Decision:** Make DB checkout lazy on `/search` and `/match` so cache hits never open a Postgres connection.

## Finish, 2026-12-30T19:12:43Z
**Student said:** "checked and approved — commit message: phase 12: Redis cache, health check and rate limiting"
**Done:** Completed Stage 6 and lazy-DB follow-up (`74 passed, 6 warnings`, live hosted `rediss://` cache verified `MISS 640.5 ms → HIT 102.0 ms → MISS 464.0 ms` after version bump, `/health` `200` DB+cache ok, rate limit `60`×`200` then `3`×`429` with `Retry-After: 60`, `localhost` grep empty). Updated `guide-state.md` and staged Phase 12 files + `guide-history/phase-11/` for commit `phase 12: Redis cache, health check and rate limiting`.
**Decision:** Phase 12 approved and ready to commit.
**Retrospective — What went well:** Real TDD tests caught `_read_version()` defaulting to `1` instead of `0` immediately, and live latency benchmarking caught eager `Depends(get_db)` — moving DB checkout behind Redis cut cache `HIT` from `3822.6 ms` to `102.0 ms`.
**Retrospective — What to change next phase:** Batch Redis version and payload reads into a single round-trip (via `MGET` or Lua) and remember to configure `REDIS_URL` on Render before the final Phase 13 polish & portfolio release.
