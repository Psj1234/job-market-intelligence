# Requirement Verification Questions — Phase 0 (Setup)

Please fill in the `[Answer]:` line under each question (for example: `A`, `B`, or your own answer under `Other`). Nothing in the project code will be written until you answer these and approve the requirements, execution plan, and code generation plan.

---

## Questions

### Q1. How should we manage Python packages?
A virtual environment (`.venv`) is an isolated folder that holds this project's own Python packages so they do not mix with other projects on your computer. Your system currently has `Python 3.14.2`.

- **A. (Recommended)** Create a `.venv` folder inside the project and install `requirements.txt` into it. *Why:* It keeps this project isolated, matches the `.venv/` entry in `.gitignore`, and avoids changing your global Python installation.
- **B.** Use your global `Python 3.14.2` environment directly (no `.venv`).
- **C.** Use an existing virtual environment or conda environment outside this folder (please tell me its path or name).
- **D.** Use a different Python version (for example Python 3.12 or 3.13) inside `.venv` if installed on your machine.
- **Other (please describe):**

[Answer]: A

---

### Q2. What should happen to `phases/` in the existing `.gitignore`?
Your current `.gitignore` already contains two lines: `phases/` and `.env`. Keeping `phases/` out of git means those prompt files will not be committed.

- **A. (Recommended)** Keep `phases/` in `.gitignore` and add `.venv/`, `__pycache__/`, `*.pyc`, and `.pytest_cache/` around it. *Why:* It preserves your existing repository setup while meeting every `.gitignore` requirement in the prompt.
- **B.** Replace `.gitignore` with only the five lines listed in the prompt (removing `phases/`).
- **C.** Keep `phases/` and also ignore `guide-docs/`.
- **D.** Keep `phases/` and also add common Windows/editor files (like `.vscode/` and `Thumbs.db`).
- **Other (please describe):**

[Answer]: A

---

### Q3. What should `src/config.py` do if `.env` does not exist yet or `DATABASE_URL` is missing?
Because `.env` holds your secret Adzuna keys, you create and fill `.env` yourself — it is never committed to git. If someone runs `pytest` or `scripts/setup_db.py` before creating `.env`, `src/config.py` needs clear behaviour.

- **A. (Recommended)** Fall back to `postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket` for `DATABASE_URL` and `"in"` for `ADZUNA_COUNTRY`, while leaving `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` as `None` (or empty) when unset. *Why:* Local setup, `import src.config`, and the smoke test work safely out of the box even before you create `.env`, without storing any secret keys in code.
- **B.** Do not provide a default `DATABASE_URL`; raise a clear error immediately when `DATABASE_URL` is missing from `.env`.
- **C.** Do not provide a default `DATABASE_URL`; set `DATABASE_URL = os.getenv("DATABASE_URL")` (which would be `None` without `.env`, causing the smoke test to fail until `.env` exists).
- **D.** Copy `.env.example` values as fallbacks for all four variables (empty strings for the Adzuna keys).
- **Other (please describe):**

[Answer]: A

---

### Q4. How much should `scripts/setup_db.py` do besides applying `sql/001_schema.sql`?
SQLAlchemy is a Python library that manages database connections and runs SQL safely. When Postgres starts in Docker, it takes a few seconds before it can accept connections.

- **A. (Recommended)** Apply `sql/001_schema.sql` inside a transaction (so changes succeed or fail together), print a short confirmation message, and print the tables found in the `public` schema. *Why:* It stays minimal, proves `raw_jobs` and `job_skills` exist on each run, and works safely when run twice.
- **B.** Only execute `sql/001_schema.sql` and print `"Schema applied."` (no table listing query).
- **C.** Execute `sql/001_schema.sql` with a brief retry loop (e.g., up to 10 tries, 1 second apart) in case Postgres is still booting, and print confirmation.
- **D.** Execute `sql/001_schema.sql` using a dry-run flag option (`--check`) that checks connectivity without modifying tables.
- **Other (please describe):**

[Answer]: A

---

### Q5. Should `requirements.txt` pin exact package versions?
Unpinned names (`requests`) install the latest compatible release; pinned versions (`requests==2.32.3`) lock the exact versions that worked on your machine so installs are repeatable later.

- **A. (Recommended)** List the nine packages by name as given in the prompt (unpinned) for Phase 0. *Why:* The prompt specifies the package list without version numbers, and unpinned names avoid breaking on `Python 3.14.2` if a specific old release has no prebuilt wheel.
- **B.** Pin exact versions (using `==`) after installing and verifying them with `pip`.
- **C.** Use lower-bound versions (for example `sqlalchemy>=2.0`) only for major libraries.
- **D.** Add `requirements.lock` (from `pip freeze`) alongside an unpinned `requirements.txt`.
- **Other (please describe):**

[Answer]: A
---

## Assumptions I Am Making (Please correct any that are wrong)

1. **Exact SQL schema:** `sql/001_schema.sql` will define only `raw_jobs`, `job_skills`, and `idx_job_skills_skill` exactly as written in the phase prompt, using `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS` so running it twice is safe.
2. **Loopback port binding in Docker:** `docker-compose.yml` will publish port `"127.0.0.1:5432:5432"` so Postgres is only reachable from your own computer (matching the `127.0.0.1` rule, never `localhost`).
3. **Named Docker volume:** `docker-compose.yml` will use a named volume (e.g., `pgdata`) mounted to `/var/lib/postgresql/data` so your job data persists even if you stop and recreate the container.
4. **Secrets stay out of code and git:** You will fill `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` in `.env` yourself; I will never open, print, log, or write `.env`, and Phase 0 does not connect to the Adzuna API.
5. **Minimal `README.md`:** `README.md` will contain only the project name, a one-line description, and the quickstart commands; the full documentation belongs to Phase 6.
6. **Strict Phase 0 scope:** I will not build ingestion, skill extraction, analytics SQL, Streamlit dashboard, or FastAPI code in this phase.
7. **Test-first (TDD):** In Build, I will write `tests/test_config.py` first, run `pytest` and quote the failing (red) output, then write `src/config.py` (and the remaining files), re-run `pytest`, and quote the passing (green) output.
8. **Docker inside the sandbox:** During Start, `docker compose` hit `Access is denied` reading `C:\Users\SWAMI\.docker\config.json` inside the sandbox. When we reach the Build stage and run `docker compose up -d db`, I will run the Docker command with permission to access Docker outside the sandbox (or ask you to run it if needed).
