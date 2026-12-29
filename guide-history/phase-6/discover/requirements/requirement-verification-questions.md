# Requirement Verification Questions — Phase 6 (Automation, Run Logging & Docs)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Nothing will be written until you answer these and approve the requirements, execution plan, and code generation plan.

---

## Questions

### Q1. Where should the `ingest_runs` table SQL live?
`CREATE TABLE IF NOT EXISTS ingest_runs (...)` is safe to run on both brand-new and existing databases.

- **A. (Recommended)** Add `CREATE TABLE IF NOT EXISTS ingest_runs (...)` to `sql/001_schema.sql` so `python scripts/setup_db.py` creates all three tables (`raw_jobs`, `job_skills`, `ingest_runs`) cleanly everywhere. *Why:* Keeps database setup in one command without adding an extra setup script.
- **B.** Create a separate `sql/003_ingest_runs.sql` file and apply it separately.
- **C.** Create `ingest_runs` dynamically inside `run_ingest.py` and `run_skills.py` (mixes schema management into pipeline runners).
- **D.** Same as A, plus add an index on `(status, finished_at)`.
- **Other (please describe):**

[Answer]: A

---

### Q2. How many rows should `ingest_runs` record per run?
The table columns are: `id, started_at, finished_at, source, query, rows_fetched, rows_upserted, status, error`.

- **A. (Recommended)** Log **one row per query** in `run_ingest.py` (`source="jsearch"`, `query=full_query`, `status="success"` or `"failed"`, safe error message with no secrets) and **one row per run** in `run_skills.py` (`source="skills"`, `query="all_jobs"`, `rows_fetched=jobs_scanned`, `rows_upserted=inserted_rows`, `status="success"` or `"failed"`). *Why:* Uses the `query` column meaningfully and shows exactly which keyword succeeded or failed.
- **B.** Log only one summary row for the entire `run_ingest.py` run (`query="all_queries"`).
- **C.** Log only successful runs (no `"failed"` rows).
- **D.** Add an extra `credits_used` column (changes the exact table schema requested in the prompt).
- **Other (please describe):**

[Answer]: A

---

### Q3. Should `src/config.py` normalise `postgres://` / `postgresql://` URLs for all scripts and GitHub Actions?
GitHub Actions passes `DATABASE_URL` from repository secrets; cloud Postgres providers (like Neon) often use `postgresql://` or `postgres://`, while SQLAlchemy + `psycopg2` expects `postgresql+psycopg2://`.

- **A. (Recommended)** Add `normalise_database_url()` in `src/config.py` so `DATABASE_URL` works cleanly across `setup_db.py`, `run_ingest.py`, `run_skills.py`, `run_views.py`, `check_data.py`, the dashboard, and the API without crashing on `postgres://` or `postgresql://`. *Why:* Fixes the URL prefix once in one place for GitHub Actions and local runs alike.
- **B.** Leave `src/config.py` unchanged and assume the GitHub secret already starts with `postgresql+psycopg2://`.
- **C.** Normalise only inside `run_ingest.py` and `run_skills.py`.
- **D.** Create a separate `src/db.py` helper module.
- **Other (please describe):**

[Answer]: A

---

### Q4. Where should the dashboard show `"last successful run"` from `ingest_runs`?
The prompt specifies: `The dashboard shows "last successful run" from ingest_runs.`

- **A. (Recommended)** Show `"Last successful pipeline run: <timestamp UTC>"` (or `"No successful run logged yet."` if empty) as a clear caption/status line right under the dashboard title, queried with `@st.cache_data(ttl=3600)` from `ingest_runs WHERE status = 'success'`. *Why:* Keeps the 4 KPI cards focused on job-market metrics while making data freshness immediately visible.
- **B.** Add a 5th KPI metric card in the top row.
- **C.** Show separate timestamps for `jsearch` and `skills` in the sidebar.
- **D.** Add a SQL view `v_last_run` in `sql/002_views.sql` and read from it.
- **Other (please describe):**

[Answer]: A

---

### Q5. What should `.github/workflows/weekly_ingest.yml` run?
Monday at `02:00` IST (`UTC+05:30`) equals **Sunday at `20:30` UTC** (`cron: "30 20 * * 0"`). On the free JSearch plan (200 credits/month), one `--pages 5` run costs ~20 credits (~80 credits/month weekly).

- **A. (Recommended)** Run on `schedule: cron: "30 20 * * 0"` **and** `workflow_dispatch`, using Python `3.12`, installing `requirements.txt`, then running `setup_db.py` → `run_ingest.py --pages 5` → `run_skills.py` → `run_views.py` → `check_data.py` (failing on any non-zero exit). Secrets come strictly from `${{ secrets.DATABASE_URL }}` and `${{ secrets.RAPIDAPI_KEY }}` and are never printed. *Why:* Weekly stays well under the 200-credit monthly limit and `check_data.py` ensures bad data fails the workflow loudly.
- **B.** Same steps, using Python `3.13` instead of `3.12`.
- **C.** Same steps, without `check_data.py` (only ingest + skills + views).
- **D.** Same steps, with `--pages 3` (~12 credits/run, ~48/month).
- **Other (please describe):**

[Answer]: A

---

### Q6. How should we handle screenshots in `docs/`?
Because automated Chrome remote debugging isn't enabled on this machine, I cannot capture live browser screenshots automatically.

- **A. (Recommended)** Create `docs/README.md` listing the exact screenshots to save there (`dashboard.png`, `api-docs.png`, `actions-green.png`), and avoid broken `<img>` links in `README.md` until you drop the real PNGs into `docs/`. *Why:* Keeps `README.md` clean and honest with zero fake or broken images.
- **B.** Add placeholder `.gitkeep` in `docs/` only.
- **C.** Add image links in `README.md` pointing to filenames you will save later.
- **D.** Skip creating `docs/` until you take screenshots.
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 5 notes archived:** Phase 5's `guide-docs/` has been moved untouched into `guide-history/phase-5/`, and Phase 6 uses a fresh `guide-docs/`.
2. **Real numbers only:** Every finding in `README.md` and every bullet in `RESUME_BULLETS.md` will be computed directly from live Postgres queries — zero invented figures.
3. **Architecture diagram:** `README.md` will include a clean Mermaid flowchart (`JSearch API → Python Ingestion → Postgres → Skill Enrichment → SQL Views → Streamlit Dashboard & FastAPI API`, scheduled by GitHub Actions) that renders natively on GitHub.
4. **GitHub Actions secrets & triggers:** You will add `DATABASE_URL` and `RAPIDAPI_KEY` as GitHub Repository Secrets (`Settings → Secrets and variables → Actions`), push the workflow, and trigger two manual `workflow_dispatch` runs (first run + second run) so we can verify both are green.
5. **No secrets leaked:** Never open, print, log, or commit `.env`, `.env.local`, or secret values in workflow logs or error messages stored in `ingest_runs.error`.
6. **Existing tests preserved:** Phase 0–5 tests stay passing (with one tiny note: `tests/test_dashboard.py` checks `VIEW_QUERIES` has no raw tables — querying `ingest_runs` via a separate helper `load_last_successful_run()` keeps `test_dashboard.py` untouched and passing!).
7. **Loopback only & strict scope:** Use `127.0.0.1` (never `localhost`) in commands and docs; no extra features beyond Phase 6.
