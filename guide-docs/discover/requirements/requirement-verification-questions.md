# Requirement Verification Questions — Phase 1 (JSearch Ingestion)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Nothing in the project code will be written until you answer these and approve the requirements, execution plan, and code generation plan.

---

## Questions

### Q1. How should we count and print RapidAPI request credits?
On the JSearch free plan (200 credits/month), requesting `num_pages=5` returns up to 50 jobs and normally uses 5 credits. Four queries × 5 pages = 20 credits per run (40 credits total for the two required verification runs).

- **A. (Recommended)** Count `num_pages` credits for each successful `fetch_page()` call and print the total credits used at the end (for example, `Estimated credits used: 20`). *Why:* It matches the prompt's billing rule (1 credit per requested page) without making extra API calls or needing headers we must never log.
- **B.** Count `ceil(len(jobs) / 10)` credits based on how many jobs actually came back in each response.
- **C.** Track both requested credits (`num_pages` per query) and print a per-query credit line alongside the total.
- **D.** Read RapidAPI's remaining-quota response header (if present) and print only the remaining credit number — never the key or request headers.
- **Other (please describe):**

[Answer]: A

---

### Q2. What should happen if `RAPIDAPI_KEY` is missing from `.env`?
Because `src/config.py` is imported by `tests/test_config.py` and offline unit tests, failing during `import src.config` would break tests that don't need the API.

- **A. (Recommended)** Keep `RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY") or None` in `src/config.py`, and raise a clear `ValueError("RAPIDAPI_KEY is not set...")` inside `fetch_page()` before sending any HTTP request. *Why:* Offline imports and unit tests continue working safely, while running ingestion without a key fails immediately with a plain message.
- **B.** Raise an error immediately when `src/config.py` is imported and `RAPIDAPI_KEY` is missing.
- **C.** Default `RAPIDAPI_KEY` to `""` (empty string) and let the API return HTTP 401/403.
- **D.** Prompt the user interactively to paste the key into the terminal if missing (not recommended for scripts).
- **Other (please describe):**

[Answer]: A

---

### Q3. How long should `fetch_page()` wait before retrying once on HTTP 429 or 5xx?
HTTP `429` means "too many requests right now" (rate limit), and `5xx` means a temporary server error on RapidAPI's side.

- **A. (Recommended)** Wait `2` seconds (`RETRY_WAIT_SECONDS = 2`) and retry once; if the retry also fails, raise a clear `RuntimeError` with the HTTP status code (never the key or headers). *Why:* Two seconds is long enough for a brief glitch or burst limit while keeping runs fast, and it is easy to override/mock in unit tests.
- **B.** Wait `5` seconds before the single retry.
- **C.** Wait `10` seconds before the single retry.
- **D.** Honor a numeric `Retry-After` response header when present (capped at 10 seconds), falling back to `2` seconds.
- **Other (please describe):**

[Answer]: A

---

### Q4. On conflict `(source, source_job_id)`, should we update existing rows or skip them?
An **upsert** ("update or insert") uses PostgreSQL's `ON CONFLICT (source, source_job_id)` so re-running ingestion never creates duplicate rows.

- **A. (Recommended)** Use `DO UPDATE SET` to refresh all mutable job columns (`title`, `company`, `location`, `description`, `salary_min`, `salary_max`, `category`, `posted_at`, `url`, `fetched_at = NOW()`). *Why:* Re-runs keep job details and timestamps fresh while guaranteeing zero duplicate rows, and the count of rows upserted matches the number of valid rows processed.
- **B.** Use `DO NOTHING` so existing rows are left untouched once stored.
- **C.** Use `DO UPDATE` only to refresh `fetched_at = NOW()`, leaving the original job fields unchanged.
- **D.** Use `DO UPDATE` only when `title` or `description` changed (`WHERE ... IS DISTINCT FROM ...`).
- **Other (please describe):**

[Answer]: A

---

### Q5. What should happen if JSearch returns a job missing `job_id`?
In `raw_jobs`, `source_job_id` is marked `NOT NULL` because it uniquely identifies each posting alongside `source`.

- **A. (Recommended)** Skip any job whose `job_id` is missing or blank, and print how many were skipped (if any). *Why:* One incomplete item from an external API should not crash an entire paid credit batch, and reporting the skip keeps data quality visible.
- **B.** Raise a `ValueError` inside `normalise()` and stop the run.
- **C.** Generate a fallback `source_job_id` by hashing `title`, `company`, and `url`.
- **D.** Insert `""` (empty string) as `source_job_id`.
- **Other (please describe):**

[Answer]: A

---

### Q6. Should `date_posted` also be exposed as a CLI flag on `run_ingest.py`?
The prompt requires `fetch_page(query, num_pages, date_posted="all")` and `--pages` (1–20, default 5) on `run_ingest.py`.

- **A. (Recommended)** Keep the CLI minimal with only `--pages` (1–20, default `5`), while `fetch_page()` accepts `date_posted: str = "all"`. *Why:* It matches the exact prompt scope without adding unused options.
- **B.** Add `--date-posted` (default `"all"`, choices: `all`, `today`, `3days`, `week`, `month`) to `run_ingest.py`.
- **C.** Add a `JSEARCH_DATE_POSTED` environment variable to `.env.example` and `src/config.py`.
- **D.** Add `--query` to run a single keyword for testing.
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 0 notes archived:** Phase 0's `guide-docs/` folder has been moved untouched to `guide-history/phase-0/`, and Phase 1 uses a fresh `guide-docs/`.
2. **`tests/test_config.py` untouched:** Per the prompt rule, `tests/test_config.py` will not be edited; new unit tests for `normalise()` (and retry/error safety if helpful) go in a new file such as `tests/test_jsearch.py`.
3. **You update `.env` yourself:** Because I must never open, print, search, or edit `.env`, you will replace `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, and `ADZUNA_COUNTRY` in your local `.env` with `RAPIDAPI_KEY` and `JSEARCH_COUNTRY=in` (keeping `DATABASE_URL` unchanged) before we run live ingestion.
4. **Schema unchanged:** `sql/001_schema.sql` stays as-is; Phase 1 only reads/writes `raw_jobs` (`job_skills` waits for Phase 2).
5. **Exact query list & wording:** `QUERIES = ["data analyst", "data scientist", "business analyst", "analytics engineer"]`, and each call sends `query=f"{keyword} jobs in India"` to `https://jsearch.p.rapidapi.com/search-v2`.
6. **HTTP timeout & safety:** `requests.get()` will use a `timeout=30` seconds and will never print, log, or include `RAPIDAPI_KEY` or request headers in error messages.
7. **Live API credit budget:** Two runs of `python -m src.ingest.run_ingest --pages 5` (first run + no-duplicate check) use ~40 of your 200 monthly free credits.
8. **Loopback only:** Database URL continues using `127.0.0.1`, never `localhost`.
9. **Strict Phase 1 scope:** No skill extraction, analytics SQL, Streamlit dashboard, or FastAPI code is added in this phase.
