# Code Generation Plan — Phase 5 (FastAPI Search API)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: FastAPI service and mocked `TestClient` tests (TDD)
- [x] **Step 1:** Add `httpx` to `requirements.txt` and install it into `.venv` (`.\.venv\Scripts\python.exe -m pip install httpx`).
- [x] **Step 2 (TDD — Red):** Create `tests/test_api.py` using FastAPI `TestClient` and `app.dependency_overrides[get_db]` with a fake DB connection (no live Postgres needed), testing:
  - `GET /search?q=power%20bi` returns `200` with `JobSearchResult` items including sorted `skills`
  - `GET /search?q=sql&city=Bengaluru&limit=5` binds city and limit parameters correctly
  - `GET /search` (missing `q`) and `GET /search?q=` return HTTP `422`
  - `GET /search?q=sql&limit=101` and `limit=0` return HTTP `422`
  - `GET /skills?city=Bengaluru` and `GET /skills` (no city) return `SkillCount` lists
  - `GET /stats` returns `MarketStats` (`total_postings`, `distinct_companies`, `earliest_posted_at`, `latest_posted_at`, `last_ingest_at`)
  - `normalise_database_url()` rewrites `postgres://` and `postgresql://` → `postgresql+psycopg2://`
  Run `.\.venv\Scripts\pytest.exe` and record the real failing output.
- [x] **Step 3 (TDD — Green):** Create `src/api/__init__.py` and `src/api/main.py` implementing:
  - `normalise_database_url()` and `get_db()` generator dependency (`pool_pre_ping=True`)
  - Pydantic response models: `JobSearchResult`, `SkillCount`, `MarketStats`
  - `GET /search`, `GET /skills`, `GET /stats` with bound SQLAlchemy parameters
- [x] **Step 4:** Run `.\.venv\Scripts\pytest.exe -v` (confirm all tests pass, including untouched Phase 0–4 tests).
- [x] **Step 5:** Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command, probe `/docs` (`HTTP 200`), `curl.exe "http://127.0.0.1:8000/search?q=power%20bi"`, `curl.exe "http://127.0.0.1:8000/skills?city=Bengaluru"`, and `curl.exe "http://127.0.0.1:8000/stats"`, then stop the server cleanly.

## Unit 2: Render deployment and `README.md` update
- [ ] **Step 6:** Provide exact Render Web Service deployment settings (`Psj1234/job-market-intelligence`, branch `main`, build `pip install -r requirements.txt`, start `uvicorn src.api.main:app --host 0.0.0.0 --port $PORT`, env var `DATABASE_URL`) and pause for the student to deploy and share the public URL.
- [ ] **Step 7:** Verify the live Render URL (`/docs`, `/stats`, `/search?q=power%20bi`), add the **"Live Search API"** section to `README.md`, and write `guide-docs/build/test-report.md` quoting every real output (red, then green, local `curl` outputs, and live Render URL probe).

## Success criteria mapped to steps
1. `uvicorn src.api.main:app --reload` serves `/docs`, and it loads → **Step 5**
2. `curl "http://127.0.0.1:8000/search?q=power%20bi"` returns results — show the output → **Step 5**
3. `pytest` passes → **Step 4**
4. The public URL is printed and opens → **Step 6, Step 7**
5. The test report quotes each new test failing before code and passing after (red, then green) → **Step 2, Step 4, Step 7**
