# Job Market Intelligence Platform

Collects data-role job postings in India from the JSearch API (RapidAPI), stores them in Postgres, extracts required skills, and serves a dashboard and search API.

## Live Links

- **Dashboard (no login required):** https://jobmarketintelligence.streamlit.app/
- **Search API:** https://job-market-intelligence-zqzz.onrender.com (interactive docs: https://job-market-intelligence-zqzz.onrender.com/docs)

## Quickstart

```powershell
# 1. Create and activate a virtual environment, then install dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Copy the environment template and fill in your RapidAPI key and DATABASE_URL locally
Copy-Item .env.example .env

# 3. Start local Postgres on 127.0.0.1:5432, apply schema & views
docker compose up -d db
python scripts/setup_db.py
python scripts/run_views.py

# 4. Run the dashboard locally
streamlit run src/app/dashboard.py --server.address 127.0.0.1

# 5. Run the search API locally
uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000

# 6. Run the tests
pytest
```
