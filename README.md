# Job Market Intelligence Platform

Collects data-role job postings in India from the Adzuna API, stores them in Postgres, extracts required skills, and serves a dashboard and search API.

## Quickstart

```powershell
# 1. Create and activate a virtual environment, then install dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Copy the environment template and fill in your Adzuna keys locally
Copy-Item .env.example .env

# 3. Start Postgres on 127.0.0.1:5432 and apply the schema
docker compose up -d db
python scripts/setup_db.py

# 4. Run the tests
pytest
```
