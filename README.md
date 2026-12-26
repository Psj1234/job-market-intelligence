# Job Market Intelligence Platform

An end-to-end Python, SQL, Streamlit, and FastAPI data pipeline tracking data-role job postings across India.

## The Question

**Which technical skills, hiring hubs, companies, and salary ranges show up most often in data-role job postings in India?**

## Live Links

- **Interactive Dashboard (Streamlit Community Cloud, no login):** https://jobmarketintelligence.streamlit.app/
- **Search API (Render):** https://job-market-intelligence-zqzz.onrender.com
- **API Docs (Swagger UI):** https://job-market-intelligence-zqzz.onrender.com/docs

## Data Source & Licence

- **Source:** [JSearch API](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) on RapidAPI (aggregates Google for Jobs listings).
- **Queries tracked:** `data analyst`, `data scientist`, `business analyst`, and `analytics engineer` (`"<keyword> jobs in India"`, country `in`).
- **Quota:** Free plan allows `200` request credits/month (`1` credit per page of up to `10` jobs). Weekly ingestion runs use `--pages 5` per query (`~20` credits/run, `~80` credits/month).
- **Licence / Terms:** Subject to RapidAPI's Terms of Service and each original job board's terms. Raw third-party posting text is stored privately for personal/educational analysis and is not redistributed as a public raw dataset.

## Architecture

```mermaid
flowchart LR
    A["JSearch API (RapidAPI)"] -->|"Weekly cron: Sun 20:30 UTC (Mon 02:00 IST)"| B["GitHub Actions"]
    B -->|"src/ingest/run_ingest.py"| C[("PostgreSQL (raw_jobs, job_skills, ingest_runs)")]
    B -->|"src/transform/run_skills.py"| C
    B -->|"scripts/run_views.py + check_data.py"| D["6 Analytics SQL Views"]
    C --> D
    D --> E["Streamlit Dashboard (Community Cloud)"]
    D --> F["FastAPI Search API (Render)"]
    C -->|"Last successful run"| E
    C -->|"Search / Stats"| F
```

## Method

1. **Ingestion (`src/ingest/jsearch.py`, `src/ingest/run_ingest.py`):**
   - Calls `GET https://jsearch.p.rapidapi.com/search-v2` with one 2-second retry on HTTP `429`/`5xx`, never logging keys or headers.
   - **Deduplication across calls:** JSearch `/search-v2` base64-encodes `job_id` as `<stable_id>:<rotating_token>:<checksum>`, so the same posting returns a different full `job_id` on every call. `stable_job_id()` extracts the 24-character stable prefix before upserting with `ON CONFLICT (source, source_job_id) DO UPDATE`, eliminating cross-run and intra-query duplicates.
2. **Skill enrichment (`src/transform/skills.py`, `src/transform/run_skills.py`):**
   - Scans `title` and `description` separately against `24` canonical regex patterns (one per skill), tolerating minor US/UK and hyphen variants (`data visuali[sz]ation`, `scikit[- ]learn`, `power[- ]bi`, `a/b[- ]testing`, `machine[- ]learning`, `deep[- ]learning`).
   - Strict word boundaries avoid false positives (`git` never matches `"digital"`), and `r` matches standalone capital `R` only (`(?<![A-Za-z0-9&])R(?![A-Za-z0-9&])`), excluding lowercase `r`, `"HR"`, and `"R&D"`.
   - Batch-inserts with `ON CONFLICT (job_id, skill) DO NOTHING` via `psycopg2.extras.execute_values`.
3. **Analytics views & data checks (`sql/002_views.sql`, `sql/checks.sql`):**
   - Six read-only views: `v_top_skills`, `v_top_skills_by_city`, `v_skill_trend_weekly`, `v_postings_weekly`, `v_salary_by_category`, and `v_company_hiring`.
   - `scripts/check_data.py` enforces four checks (`no_null_skill`, `no_orphan_job_skills`, `no_negative_counts`, `weekly_buckets_in_order`) and exits non-zero on failure.
4. **Run logging & scheduling (`ingest_runs`, `.github/workflows/weekly_ingest.yml`):**
   - Logs every query in `run_ingest.py` and every run in `run_skills.py` to `ingest_runs` (`started_at`, `finished_at`, `source`, `query`, `rows_fetched`, `rows_upserted`, `status`, `error`).
   - Runs automatically every Monday at `02:00` IST (Sunday `20:30` UTC, `cron: "30 20 * * 0"`) and supports manual `workflow_dispatch`.
5. **Serving (`src/app/dashboard.py`, `src/api/main.py`):**
   - Streamlit dashboard reads strictly from the four analytics views (cached 1 hour) plus the latest successful `ingest_runs` timestamp.
   - FastAPI service exposes `GET /search`, `GET /skills`, and `GET /stats` with Pydantic response models, parameterized SQL, `limit` capped at `100`, and HTTP `422` validation errors.

## Key Findings (snapshot: 233 unique postings, 215 companies)

1. **SQL and Python lead data-role demand:** Across `233` unique postings (`811` skill matches, `184 / 233 = 79.0%` coverage across all `24` tracked skills), **`sql`** appears in **`116` postings (`49.8%`)** and **`python`** in **`110` (`47.2%`)**, ahead of **`machine learning`** (`65`, `27.9%`), **`power bi`** (`49`, `21.0%`), **`statistics`** (`48`, `20.6%`), and **`excel`** (`46`, `19.7%`).
2. **Hiring clusters in major metro hubs:** Outside broad `"India"` tags (`42` postings), the largest named hubs are **Bengaluru (`26`)**, **Hyderabad (`21`)**, **Gurugram (`17`)**, **Chennai (`16`)**, and **Noida (`10`)**. Top hiring companies in this snapshot include **EXL** (`4` postings, top skill `sql`), **Tiger Analytics** (`4`, `python`), and **IBM** (`3`, `sql`).
3. **Most postings omit salary:** Only **`18` of `233` postings (`7.7%`)** disclose a salary range — all `Full–time`, with a median range of **`700,000.00` to `1,500,000.00`** (`v_salary_by_category`).

## Limits

- **Sample size & quota:** `233` unique postings is a small snapshot bounded by JSearch's `200`-credit/month free tier.
- **Regex coverage:** `49` postings (`21.0%`) matched none of the `24` tracked skills; abbreviations like `ML`, `DL`, or `sklearn` are not counted to avoid false positives.
- **Missing fields:** `28` of `233` postings lack `posted_at` (excluded from weekly views); only `18` state a salary.
- **Location granularity:** When JSearch omits `job_city`, the fallback `job_location` records broader labels such as `"India"` (`42` rows) or `"Anywhere"` (`7` rows).
- **Free-tier hosting:** Render's free web service sleeps when idle and can take ~20–50 seconds to wake on the first request.

## Screenshots

See [docs/README.md](docs/README.md) for the screenshot checklist (`dashboard.png`, `api-docs.png`, `actions-green.png`).

## How to Run Locally

```powershell
# 1. Create and activate a virtual environment, then install dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Copy the environment template and fill in your RapidAPI key and DATABASE_URL locally
Copy-Item .env.example .env

# 3. Start local Postgres on 127.0.0.1:5432 and apply schema
docker compose up -d db
python scripts/setup_db.py

# 4. Run ingestion, skill enrichment, SQL views, and data checks
python -m src.ingest.run_ingest --pages 5
python -m src.transform.run_skills
python scripts/run_views.py
python scripts/check_data.py

# 5. Start the dashboard (http://127.0.0.1:8501)
streamlit run src/app/dashboard.py --server.address 127.0.0.1

# 6. Start the search API (http://127.0.0.1:8000/docs)
uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000

# 7. Run the full test suite (no live Postgres required for unit tests)
pytest
```
