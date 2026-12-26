# Execution Plan — Phase 5 (FastAPI Search API)

This plan splits Phase 5 into two small units of work, built test-first (TDD) and verified with bare `pytest`, local `uvicorn` + `curl` checks on `127.0.0.1:8000`, and a live Render deployment URL.

## Unit 1: FastAPI service and mocked `TestClient` tests (TDD)
1. **Add `httpx` to `requirements.txt` and install into `.venv`** — required by FastAPI's `TestClient`.
2. **Test first (red): create `tests/test_api.py`** — using FastAPI `TestClient` and `app.dependency_overrides[get_db]` with a fake DB connection (no live Postgres needed), test:
   - `GET /search?q=power%20bi` returns `200` and matches `JobSearchResult` schema including sorted `skills`
   - `GET /search?q=sql&city=Bengaluru&limit=5` binds city and limit parameters properly
   - `GET /search` (missing `q`) and `GET /search?q=` return HTTP `422`
   - `GET /search?q=sql&limit=101` and `limit=0` return HTTP `422`
   - `GET /skills?city=Bengaluru` and `GET /skills` (no city) return `SkillCount` lists
   - `GET /stats` returns `MarketStats` (`total_postings`, `distinct_companies`, `earliest_posted_at`, `latest_posted_at`, `last_ingest_at`)
   - `normalise_database_url()` rewrites `postgres://` and `postgresql://` to `postgresql+psycopg2://`
   Run bare `pytest` and quote the failing output (`ModuleNotFoundError: No module named 'src.api'`).
3. **Create `src/api/__init__.py` and `src/api/main.py`** — implement:
   - `normalise_database_url()` and `get_db()` generator dependency (using `src.config.DATABASE_URL`, `pool_pre_ping=True`)
   - Pydantic response models: `JobSearchResult`, `SkillCount`, `MarketStats`
   - `GET /search`, `GET /skills`, `GET /stats` using parameterized SQLAlchemy queries (no SQL injection)
   - `FastAPI(title="Job Market Intelligence API")` so `/docs` loads cleanly
4. **Verify locally (green)** — run bare `pytest` (including untouched Phase 0–4 tests), then start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` and probe `/docs`, `GET /search?q=power%20bi`, `GET /skills?city=Bengaluru`, and `GET /stats` in the same command before stopping it.

## Unit 2: Render deployment and `README.md` update
5. **Deploy on Render** — guide the student to deploy the FastAPI service from `https://github.com/Psj1234/job-market-intelligence.git` (`main` branch, build command `pip install -r requirements.txt`, start command `uvicorn src.api.main:app --host 0.0.0.0 --port $PORT`, env var `DATABASE_URL` pointing to their populated cloud Postgres DB).
6. **Verify public URL & update `README.md`** — once the student provides the live Render URL, probe `/stats`, `/docs`, and `/search?q=power%20bi`, add the **"Live Search API"** section to `README.md`, and write `guide-docs/build/test-report.md` quoting every real output.

## Tests to write and run
- `tests/test_api.py` (TDD: red before `src/api/main.py`, green after; mocked DB via `TestClient`).
- Existing Phase 0–4 tests (untouched), run via bare `pytest`.
- Local `uvicorn` + `curl` checks on `127.0.0.1:8000` + live Render URL verification.

## What we will not do
- Will not open, print, search, or commit `.env` or `.env.local`.
- Will not edit Phase 0–4 tests, `sql/001_schema.sql`, `sql/002_views.sql`, or `src/app/dashboard.py`.
- Will not build automation/scheduling (Phase 6) or rewrite the full README.
- Will not use `localhost` anywhere (only `127.0.0.1`).
