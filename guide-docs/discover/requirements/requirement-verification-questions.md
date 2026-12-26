# Requirement Verification Questions — Phase 5 (FastAPI Search API)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Nothing will be written until you answer these and approve the requirements, execution plan, and code generation plan.

---

## Questions

### Q1. Which hosting platform should we target for deploying the API?
Both Render and Hugging Face Spaces offer free tiers for public FastAPI apps connected to your cloud Postgres database.

- **A. (Recommended)** **Render** Python Web Service (start command: `uvicorn src.api.main:app --host 0.0.0.0 --port $PORT`, with `DATABASE_URL` set in Render Environment Variables). *Why:* Runs FastAPI natively from your GitHub repo without needing a Dockerfile or custom port `7860` setup.
- **B.** **Hugging Face Spaces** (Docker SDK with a small `Dockerfile` exposing port `7860`).
- **C.** Render with a `render.yaml` Blueprint file added to the repo.
- **D.** Build and verify locally first; you will pick a host and deploy manually later.
- **Other (please describe):**

[Answer]: A

---

### Q2. How should `GET /search?q=&city=&limit=` match `q` and `city`?
`ILIKE` is PostgreSQL's case-insensitive substring match (`%power bi%`). Full-text search (`tsvector`) stems words instead, which behaves differently on multi-word tool names like `power bi`.

- **A. (Recommended)** Use parameterized **`ILIKE`** on `raw_jobs.title` and `raw_jobs.description` for `q`, and case-insensitive `ILIKE` on `raw_jobs.location` when `city` is provided (returning `job_id`, `title`, `company`, `city`, `url`, `posted_at`, and alphabetically sorted `skills`). *Why:* Handles exact tool phrases like `"power bi"` and `"a/b testing"` reliably with zero schema changes and is safe against SQL injection.
- **B.** Use PostgreSQL full-text search (`to_tsvector` / `plainto_tsquery`).
- **C.** Use `ILIKE` for `q` and exact case-insensitive match (`LOWER(location) = LOWER(:city)`) for `city`.
- **D.** Also match `q` against `company` in addition to `title` and `description`.
- **Other (please describe):**

[Answer]: A

---

### Q3. What default and validation rules should `q` and `limit` use on `GET /search`?
FastAPI validates query parameters automatically using `Query(...)` and returns HTTP `422 Unprocessable Entity` with a clear JSON error body when rules are violated.

- **A. (Recommended)** `q: str = Query(..., min_length=1)` (missing or empty `q` → HTTP `422`) and `limit: int = Query(default=20, ge=1, le=100)` (`limit > 100` or `< 1` → HTTP `422`). *Why:* Enforces both the cap at `100` and the clear `422` error automatically in FastAPI and in `/docs`.
- **B.** Default `limit=25`, silently clamp values above `100` down to `100`.
- **C.** Default `limit=10`, validated `1..100`.
- **D.** Default `limit=50`, validated `1..100`.
- **Other (please describe):**

[Answer]: A

---

### Q4. How should `GET /skills?city=` behave when `city` is omitted?
`v_top_skills_by_city` stores `(city, skill, postings)`.

- **A. (Recommended)** When `city` is provided, return top skills matching `LOWER(city) = LOWER(:city)` ordered by `postings DESC, skill ASC`; when `city` is omitted, return `SUM(postings)` grouped by `skill` from `v_top_skills_by_city` ordered by `postings DESC, skill ASC`. *Why:* Always returns clean `(skill, postings)` data whether someone filters to one city or calls `/skills` directly.
- **B.** Require `city` (`422` if omitted).
- **C.** Return raw `(city, skill, postings)` rows from `v_top_skills_by_city` when `city` is omitted.
- **D.** Also add an optional `limit` query param (default `20`).
- **Other (please describe):**

[Answer]: A

---

### Q5. Should we add `httpx` to `requirements.txt`?
We checked `.venv` during Start and found `httpx` is not installed (`ModuleNotFoundError`). FastAPI's `TestClient` requires `httpx` to run tests.

- **A. (Recommended)** Add `httpx` to `requirements.txt` and install it into `.venv`. *Why:* Keeps `requirements.txt` honest so anyone installing it can run `pytest` immediately.
- **B.** Install `httpx` into `.venv` only without updating `requirements.txt`.
- **C.** Add a separate `requirements-dev.txt` containing `httpx` and `pytest`.
- **D.** Skip `TestClient` and call route functions directly (would miss the prompt rule requiring `TestClient`).
- **Other (please describe):**

[Answer]: A

---

### Q6. How should `src/api/main.py` handle database connections so it works locally, on Render, and in mock tests?
Cloud Postgres URLs (e.g. Neon) often begin with `postgres://` or `postgresql://`, while SQLAlchemy + `psycopg2` expects `postgresql+psycopg2://`.

- **A. (Recommended)** Use a small `normalise_database_url()` helper in `src/api/main.py` (using `src.config.DATABASE_URL`, with `pool_pre_ping=True`) and FastAPI `Depends(get_db)` so unit tests swap in a fake DB via `app.dependency_overrides[get_db]`. *Why:* Keeps unit tests completely free of live Postgres while matching Render and local setups cleanly.
- **B.** Move `normalise_database_url()` into `src/config.py` so both dashboard and API reuse it.
- **C.** Call `create_engine(DATABASE_URL)` directly with no URL normalisation.
- **D.** Create a separate `src/db.py` helper module.
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 4 notes archived:** Phase 4's `guide-docs/` has been moved untouched into `guide-history/phase-4/`, and Phase 5 uses a fresh `guide-docs/`.
2. **Pydantic response models:** Every endpoint (`/search`, `/skills`, `/stats`) defines explicit Pydantic response models (`JobSearchResult`, `SkillCount`, `MarketStats`).
3. **`/stats` query source:** `total_postings` (`COUNT(*)`), `distinct_companies` (`COUNT(DISTINCT company)`), `earliest_posted_at` / `latest_posted_at`, and `last_ingest_at` (`MAX(fetched_at)`) are read safely from `raw_jobs` (all read-only `SELECT`s).
4. **No live Postgres needed for `pytest`:** `tests/test_api.py` uses FastAPI `TestClient` with `app.dependency_overrides[get_db]` and a mocked DB connection.
5. **Existing tests preserved:** Phase 0–4 test files stay untouched and passing (run via bare `pytest`).
6. **Secrets & loopback:** Never open, print, search, or commit `.env` or `.env.local`; use `127.0.0.1:8000` (never `localhost`) in commands and docs.
7. **Strict Phase 5 scope:** No scheduler, full README rewrite, or dashboard changes beyond adding the live API URL to `README.md`.
