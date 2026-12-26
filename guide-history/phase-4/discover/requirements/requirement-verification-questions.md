# Requirement Verification Questions — Phase 4 (Dashboard & Deployment)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Streamlit Community Cloud cannot reach local Docker Postgres (`127.0.0.1:5432`), so Q1–Q2 cover how the public dashboard connects to Postgres (for example, your Neon setup). Nothing will be written until you answer and approve the plans.

---

## Questions

### Q1. How should the public Streamlit dashboard get its cloud Postgres database?
A local Docker database only lives on your computer. For a public URL to open without login, Streamlit Community Cloud needs a cloud Postgres database such as **Neon**.

- **A. (Recommended)** Mirror our existing Phase 0–3 schema, `raw_jobs` (`233` rows), `job_skills` (`811` rows), and all 6 views into a **Neon** project (0 extra RapidAPI credits spent!), and put its connection URL in Streamlit Community Cloud Secrets. *Why:* The live dashboard shows the exact same verified dataset without spending more API credits.
- **B.** Create/use a fresh Neon database and re-run `setup_db.py`, `run_ingest.py`, `run_skills.py`, and `run_views.py` against it (uses ~20 RapidAPI credits).
- **C.** You already have a populated cloud Postgres database — you will add its `DATABASE_URL` in Streamlit Secrets during deployment.
- **D.** Build and verify the dashboard locally first; you will connect Neon and deploy to Streamlit Community Cloud manually from my instructions.
- **Other (please describe):**

[Answer]: C

---

### Q2. How should `src/app/dashboard.py` read `DATABASE_URL` both locally and on Streamlit Cloud?
Streamlit Community Cloud stores secrets in `st.secrets["DATABASE_URL"]` rather than a `.env` file, and SQLAlchemy + `psycopg2` expects the URL prefix `postgresql+psycopg2://` (Neon URLs often start with `postgresql://` or `postgres://`).

- **A. (Recommended)** Read `st.secrets["DATABASE_URL"]` first (safely falling back if no `secrets.toml` exists), otherwise use `src.config.DATABASE_URL`, and automatically rewrite a `postgres://` or `postgresql://` prefix to `postgresql+psycopg2://`. *Why:* The exact same code runs locally on `127.0.0.1:5432` and publicly on Neon without touching `.env` or `src/config.py`.
- **B.** Read only `os.getenv("DATABASE_URL")` (depends on environment variable injection).
- **C.** Update `src/config.py` to import `streamlit` (not recommended — couples CLI scripts to Streamlit).
- **D.** Read strictly from `st.secrets["DATABASE_URL"]` (breaks local runs without `.streamlit/secrets.toml`).
- **Other (please describe):**

[Answer]: A

---

### Q3. What should the sidebar `minimum postings` slider filter?
In our real data right now, `v_company_hiring.postings` ranges from `1` to `4`, while `v_top_skills_by_city.postings` has higher counts (e.g., `Bengaluru` + `sql`).

- **A. (Recommended)** Apply `minimum postings` to **both** the city-skills chart (`v_top_skills_by_city`) and the company hiring table (`v_company_hiring`), with slider range `1` to `max(10, max_postings_seen)` (default `1`). *Why:* Both filtered widgets react together, and sliding higher than the max value makes it easy to confirm the empty-filter message works with no crash.
- **B.** Apply `minimum postings` only to the company hiring table (`v_company_hiring`), slider range `1` to `max_company_postings` (`1–4`).
- **C.** Apply `minimum postings` to every chart including `v_top_skills` and `v_postings_weekly`.
- **D.** Apply to both city-skills and company table, with range strictly `1` to `max_postings_seen` (default `1`).
- **Other (please describe):**

[Answer]: A

---

### Q4. What should be selected by default in the sidebar `city` multi-select filter?
`v_top_skills_by_city` has many city values (`India`, `Bengaluru`, `Hyderabad`, `Gurugram`, `Chennai`, `Pune`, `Noida`, `Anywhere`, `Mumbai`, etc.).

- **A. (Recommended)** Default to **no cities selected** (empty selection = show all cities, with a short help hint: `"Leave empty to include all cities."`). *Why:* Keeps the sidebar clean while still supporting multi-select filtering for any combination of cities.
- **B.** Pre-select the top 5 locations by posting count.
- **C.** Pre-select every city in the dataset.
- **D.** Single-select dropdown with `"All cities"` (differs from the prompt's multi-select requirement).
- **Other (please describe):**

[Answer]: A

---

### Q5. Which charting library should the dashboard use?
`altair` is already installed automatically as a dependency of `streamlit`, so no extra package is needed.

- **A. (Recommended)** Use **Altair** (`st.altair_chart(..., use_container_width=True)`) for the two sorted horizontal bar charts and the weekly line chart. *Why:* Keeps bar charts sorted from highest to lowest (instead of alphabetical), gives clean titles and hover tooltips, and adds zero extra dependencies to `requirements.txt`.
- **B.** Use Streamlit's built-in `st.bar_chart` and `st.line_chart`.
- **C.** Add `plotly` to `requirements.txt` for interactive charts.
- **D.** Add `matplotlib` to `requirements.txt` for static charts.
- **Other (please describe):**

[Answer]: A

---

### Q6. What should we update in `README.md` alongside adding the live dashboard URL?
`README.md` currently still says "Adzuna API" from Phase 0.

- **A. (Recommended)** Add a **"Live Dashboard"** section with the public Streamlit URL and update the one-line description / quickstart note from "Adzuna" to "JSearch" (keeping it short — full README is Phase 6). *Why:* Avoids confusing visitors reading your public repo while staying brief.
- **B.** Only add the live Streamlit URL line; leave the Adzuna wording untouched until Phase 6.
- **C.** Add the live URL plus a short "Deploy on Streamlit Cloud" checklist.
- **D.** Leave `README.md` unchanged until Phase 6 (would miss the prompt requirement).
- **Other (please describe):**

[Answer]: A

---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Phase 3 notes archived:** Phase 3's `guide-docs/` has been moved untouched to `guide-history/phase-3/`, and Phase 4 uses a fresh `guide-docs/`.
2. **Views only:** `src/app/dashboard.py` queries strictly from `v_top_skills`, `v_postings_weekly`, `v_top_skills_by_city`, and `v_company_hiring` — never from `raw_jobs` or `job_skills`.
3. **KPI math from views:** Total postings (`SUM(postings)`) and distinct companies (`COUNT(*)`) come from `v_company_hiring`; top skill and SQL share (`share_pct` where `skill = 'sql'`) come from `v_top_skills`.
4. **Query caching:** Every view loader is decorated with `@st.cache_data(ttl=3600)`.
5. **Titles, captions & empty states:** Every chart has a clear title and a one-line "so what" caption; empty filter results show `st.info(...)` instead of raising an exception.
6. **Testable helpers:** Pure helper functions (URL normalisation, KPI calculation, dataframe filtering) live in `src/app/dashboard.py` (or a small helper module if cleaner — keeping everything inside `src/app/dashboard.py` matches the prompt task) and are unit-tested via TDD in `tests/test_dashboard.py`.
7. **Secrets & git hygiene:** Never open, print, search, or commit `.env`, `.env.local`, or `.streamlit/secrets.toml`. Untracked `schema.sql` and `.gitignore` will be left untouched unless you ask.
8. **Strict Phase 4 scope:** No FastAPI search API (Phase 5) or automation scheduler (Phase 6) is added in this phase.
