# G.U.I.D.E. State — Phase 0 (Setup)

- **Current phase:** Phase 0 of 7 — Project skeleton and database setup
- **Current stage:** 7. Finish (Deploy) — complete; files staged, key check passed, awaiting commit request and message
- **Next stage:** Commit Phase 0 (only when student asks, with their message), then begin Phase 1

## Stages completed
- [x] 1. Start (2026-12-25T10:21:31Z)
- [x] 2. Requirements (Discover) — approved (2026-12-25T12:11:34Z)
- [x] 3. User stories — skipped (not requested for Phase 0)
- [x] 4. Execution plan (Discover) — approved (2026-12-25T12:14:24Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-25T12:20:53Z)
- [x] 6. Code and test run (Build) — complete, including bare `pytest` fix (`tests/__init__.py`), manually checked and approved (2026-12-25T12:50:10Z)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; key check run on staged files (2026-12-25T12:50:10Z)

## Decisions recorded
- Q1: A (`.venv` inside project)
- Q2: A (keep `phases/` and `.env` in `.gitignore`, add the rest)
- Q3: A (safe local defaults for `DATABASE_URL` and `ADZUNA_COUNTRY`; `None` for Adzuna keys)
- Q4: A (`setup_db.py` applies SQL in a transaction, prints confirmation, lists `public` tables)
- Q5: A (unpinned package names in `requirements.txt`)
- Port 5432 conflict: Option A (student stopped local `postgresql-x64-18` service so Docker Postgres uses `127.0.0.1:5432`)
- Bare `pytest` fix: added empty `tests/__init__.py` so pytest adds the project root to `sys.path`
