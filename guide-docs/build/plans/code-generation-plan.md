# Code Generation Plan — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Dependencies, schema, resume helpers, `/profile/*` routes & cleanup script (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_resume.py` testing:
  - PDF parsing via `extract_pdf_text()` (valid minimal PDF bytes; corrupt bytes raise `ValueError`)
  - `POST /profile/resume` (default `retention_days=10`, extracts skills with `extract_skills()`, upserts `resumes`, replaces `user_skills`, never returns PDF bytes)
  - `POST /profile/resume` with `retention_days=30`, and blank-text PDF returning `200`, `skills_count=0`, and a scanned-PDF hint `"message"`
  - `POST /profile/resume` rejections: non-PDF extension/content-type or bad `%PDF-` magic bytes (`400`), corrupt PDF (`400`), > 5 MB (`413`), invalid `retention_days` (`422`), missing JWT (`401`)
  - `GET /profile/resume` (metadata only, never `file_bytes`; `404` when missing; `401` without JWT)
  - `DELETE /profile/resume` (deletes both `resumes` and `user_skills`, says a new resume is needed; `401` without JWT)
  - `GET /profile/skills` (returns sorted skills even when no `resumes` row exists; `401` without JWT)
  - `scripts/cleanup_resumes.py` deletes `resumes WHERE expires_at < NOW()` only (never `user_skills`)
  - `sql/005_resumes.sql` schema assertions and `.github/workflows/cleanup_resumes.yml` YAML assertions (`cron: "30 21 * * *"`, `workflow_dispatch`, `secrets.DATABASE_URL`, `scripts/cleanup_resumes.py`)
  Run `.\.venv\Scripts\pytest.exe` and quote the real failing output.
- [x] **Step 2:** Add `pypdf` to `requirements.txt` and install it into `.venv`.
- [x] **Step 3:** Add `resumes` and `user_skills` to `sql/001_schema.sql`; create idempotent `sql/005_resumes.sql` and `scripts/migrate_resumes.py`.
- [x] **Step 4:** Create `src/api/resume.py` (validation helpers, `MAX_RESUME_BYTES = 5 * 1024 * 1024`, `extract_pdf_text()`, Pydantic models, SQL constants).
- [x] **Step 5:** Wire `POST /profile/resume`, `GET /profile/resume`, `DELETE /profile/resume`, and `GET /profile/skills` into `src/api/main.py` with `Depends(get_current_user)` and `Depends(get_db)`.
- [x] **Step 6:** Create `scripts/cleanup_resumes.py` and `.github/workflows/cleanup_resumes.yml`.
- [x] **Step 7 (TDD — Green):** Run bare `.\.venv\Scripts\pytest.exe -v` and confirm all tests pass (Phase 0–8 test files untouched).

## Unit 2: Live migration, end-to-end verification & test report
- [x] **Step 8:** Run `.\.venv\Scripts\python.exe scripts/migrate_resumes.py` **twice** against Postgres to verify idempotency.
- [x] **Step 9:** Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command and verify end-to-end with a real generated PDF:
  - Upload (`retention_days` default `10`) → query `resumes` (1 row, `expires_at` ~10 days out) and `user_skills` (filled)
  - Re-upload (`retention_days=30`) → query `resumes` (still 1 row, refreshed expiry ~30 days out) and `user_skills` (replaced)
  - Set `expires_at` to the past → run `scripts/cleanup_resumes.py` → confirm `resumes` deleted (`0` rows), `user_skills` preserved, `GET /profile/resume` returns `404`, `GET /profile/skills` returns `200`
  - Re-upload → call `DELETE /profile/resume` → confirm both `resumes` and `user_skills` are `0` rows and response says a new resume is needed
  - Stop server cleanly.
- [x] **Step 10:** Check for `localhost` references and write `guide-docs/build/test-report.md` quoting every real output.

## Success criteria mapped to steps
1. Upload PDF → `user_skills` filled, `resumes` has 1 row with `expires_at` 10 days out; re-upload replaces row & refreshes expiry → **Step 9**
2. `DELETE /profile/resume` removes resume row & user's skills → **Step 7, Step 9**
3. Cleanup run deletes expired resume row but leaves `user_skills` → **Step 7, Step 9**
4. `pytest` passes → **Step 7**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 7, Step 10**
