# Requirements — Phase 5 (FastAPI Search API)

## Goal
Build a read-only FastAPI service (`src/api/main.py`) exposing `/search`, `/skills`, and `/stats` with Pydantic response models and mocked `TestClient` tests, verify it locally at `http://127.0.0.1:8000`, deploy it publicly on Render, and add the live URL to `README.md`.

## Functional Requirements (with tests)
- **R1. Dependency & DB setup:** Add `httpx` to `requirements.txt` and install it into `.venv` so FastAPI `TestClient` works. `src/api/main.py` normalises `postgres://` / `postgresql://` → `postgresql+psycopg2://`, uses `src.config.DATABASE_URL` with `pool_pre_ping=True`, and injects connections via `Depends(get_db)` for clean test overrides. *Test:* mocked `TestClient` tests run without live Postgres.
- **R2. `GET /search?q=&city=&limit=`:** Validates `q: str = Query(..., min_length=1)` and `limit: int = Query(default=20, ge=1, le=100)` (`422` when `q` is missing/empty or `limit` is out of range). Uses parameterized `ILIKE` on `raw_jobs.title` and `description` (and `location` if `city` is given), returning `list[JobSearchResult]` (`job_id`, `title`, `company`, `city`, `url`, `posted_at`, `skills` sorted alphabetically). *Test:* `tests/test_api.py` (TDD: red before code, green after) checks valid search, city filter, missing `q` → `422`, `limit > 100` → `422`; live `curl "http://127.0.0.1:8000/search?q=power%20bi"` returns results.
- **R3. `GET /skills?city=`:** Queries `v_top_skills_by_city` — filters `LOWER(city) = LOWER(:city)` when provided, else aggregates `SUM(postings)` grouped by `skill`, returning `list[SkillCount]` (`skill`, `postings`) ordered by `postings DESC, skill ASC`. *Test:* `tests/test_api.py` checks both city-filtered and unfiltered calls.
- **R4. `GET /stats`:** Queries `raw_jobs` and returns `MarketStats` (`total_postings`, `distinct_companies`, `earliest_posted_at`, `latest_posted_at`, `last_ingest_at`). *Test:* `tests/test_api.py` checks response schema and values.
- **R5. Docs & Render deployment:** `/docs` loads locally (`uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000`), service deploys publicly on Render (`uvicorn src.api.main:app --host 0.0.0.0 --port $PORT`, `DATABASE_URL` env var), and the live URL is added to `README.md`. *Test:* verify `/docs` and live URL open.

## Guardrails
- **SQL injection safety:** Every query parameter uses bound SQLAlchemy parameters (`:q`, `:city`, `:limit`).
- **No secrets leaked:** Never open, print, search, or commit `.env` / `.env.local`.
- **Loopback & scope:** Use `127.0.0.1` (never `localhost`) in commands and docs; do not edit Phase 0–4 tests or build scheduler/automation code.
