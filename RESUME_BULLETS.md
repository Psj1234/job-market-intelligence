# Resume Bullets — Job Market Intelligence Platform

Every figure below comes directly from verified PostgreSQL, pytest, and deployment outputs in this repository.

- Built an end-to-end **India Job Market Intelligence Platform** (Python, PostgreSQL, SQLAlchemy, Streamlit, FastAPI, GitHub Actions) collecting **`233` unique data-role postings across `215` companies**, with a live public dashboard (`jobmarketintelligence.streamlit.app`) and REST API (`job-market-intelligence-zqzz.onrender.com`).
- Diagnosed and fixed a rotating base64 token bug in JSearch `/search-v2` job IDs using TDD (`stable_job_id()`), removing **`153` duplicate rows** (`366 → 213`) and achieving **`0` duplicate source IDs and `0` duplicate URLs** on live re-ingestion.
- Engineered a regex skill-enrichment pipeline across **`24` technical skills** (case-sensitive standalone `R`, US/UK spelling tolerance, and batched `execute_values` upserts), extracting **`811` `(job_id, skill)` links** across **`79.0%` (`184 / 233`) of postings** — revealing SQL (`49.8%`), Python (`47.2%`), and machine learning (`27.9%`) as top requirements while only **`7.7%` (`18 / 233`)** disclose salary (median `700,000–1,500,000`).
- Designed **6 idempotent PostgreSQL analytics views** and **4 automated SQL data-quality checks** (`scripts/check_data.py`), exposed through a cached Streamlit dashboard (`ttl=3600`) and a validated FastAPI search service (`/search`, `/skills`, `/stats` with Pydantic models and HTTP `422` validation), covered by **`34` passing pytest tests**.
- Automated weekly refreshes via **GitHub Actions** (`cron: "30 20 * * 0"` / Monday `02:00` IST + `workflow_dispatch`) with **`ingest_runs` audit logging**, keeping usage within JSearch's **`200`-credit/month** free tier (`~20` credits/run).
