# G.U.I.D.E. State — Phase 5 (FastAPI Search API)

- **Current phase:** Phase 5 of 7 — FastAPI search API and public deployment
- **Current stage:** 7. Finish (Deploy) — complete; committing with student's message `phase 5: FastAPI search service deployed on Render`
- **Next stage:** Begin Phase 6 (Automation and documentation)

## Stages completed
- [x] 1. Start (2026-12-26T18:18:04Z) — Phase 4 notes archived to `guide-history/phase-4/`
- [x] 2. Requirements (Discover) — approved (2026-12-26T18:56:00Z)
- [x] 3. User stories — skipped (not requested for Phase 5)
- [x] 4. Execution plan (Discover) — approved (2026-12-26T18:56:53Z)
- [x] 5. Code generation plan (Build) — approved (2026-12-26T18:57:53Z)
- [x] 6. Code and test run (Build) — Steps 1–7 complete (`28 passed in 5.92s`, local & Render `/docs`, `/stats`, `/search`, `/skills` verified, `README.md` updated)
- [x] 7. Finish (Deploy) — audit retrospective and state updated; ready for key check and commit (2026-12-26T19:19:39Z)

## Decisions recorded
- Q1: A (deploy on Render Python Web Service)
- Q2: A (parameterized `ILIKE` on `title`/`description` for `q`, and on `location` for `city`)
- Q3: A (`q` `min_length=1`, `limit` default `20`, validated `1..100`, automatic HTTP `422`)
- Q4: A (`GET /skills?city=` filters `LOWER(city) = LOWER(:city)`, or aggregates `SUM(postings)` across all cities when omitted)
- Q5: A (add `httpx` to `requirements.txt` and install in `.venv`)
- Q6: A (`normalise_database_url()` in `src/api/main.py` with `pool_pre_ping=True` and FastAPI `Depends(get_db)`)
