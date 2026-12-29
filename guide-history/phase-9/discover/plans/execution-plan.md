# Execution Plan — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

## Unit 1: Migration, PDF parser, `/profile/*` endpoints & cleanup script (TDD)
Files to add or change, in order:
1. **`tests/test_resume.py`** (new, written first for TDD Red):
   - `test_extract_pdf_text_and_rejects_corrupt_bytes`: parses text from a minimal valid PDF and raises `ValueError` on corrupt bytes.
   - `test_upload_resume_parses_skills_and_sets_10_day_default`: `POST /profile/resume` returns `200`, extracts skills with `extract_skills()`, upserts `resumes` with `retention_days=10`, replaces `user_skills`, and never echoes PDF bytes.
   - `test_upload_resume_accepts_30_days_and_blank_text_message`: `retention_days=30` passed through; blank extracted text returns `200`, `skills_count=0`, and `"message"` noting no text found / scanned PDF.
   - `test_upload_resume_rejects_non_pdf_large_file_bad_retention_and_no_auth`: `400` on wrong extension / bad `%PDF-` magic bytes / corrupt PDF, `413` on > 5 MB, `422` on `retention_days=15`, `401` without JWT.
   - `test_get_resume_metadata_never_returns_bytes_and_404_when_missing`: `GET /profile/resume` returns metadata only (`file_name`, `uploaded_at`, `expires_at`, `skills_count`), `404` when absent, `401` without JWT.
   - `test_delete_resume_removes_resume_and_skills`: `DELETE /profile/resume` deletes both `resumes` and `user_skills` for the user and returns a message saying a new resume is needed.
   - `test_get_profile_skills_works_without_resume_row`: `GET /profile/skills` returns sorted skills with `200` even when no `resumes` row exists; `401` without JWT.
   - `test_cleanup_resumes_deletes_only_expired_resumes`: verifies `scripts/cleanup_resumes.py` deletes `resumes WHERE expires_at < NOW()` and never touches `user_skills`.
   - `test_resumes_migration_and_workflow_files`: checks `sql/005_resumes.sql` and `.github/workflows/cleanup_resumes.yml` (`cron: "30 21 * * *"`, `workflow_dispatch`, `secrets.DATABASE_URL`, `scripts/cleanup_resumes.py`).
2. **`requirements.txt`** & `.venv` install: add `pypdf`.
3. **`sql/001_schema.sql`**, **`sql/005_resumes.sql`** (new), **`scripts/migrate_resumes.py`** (new): idempotent `resumes` and `user_skills` tables.
4. **`src/api/resume.py`** (new): `MAX_RESUME_BYTES = 5 * 1024 * 1024`, PDF magic-byte/extension validation, `extract_pdf_text(file_bytes)` using `pypdf`, Pydantic response models (`ResumeMetadata`, `ResumeUploadResponse`, `DeleteResumeResponse`, `UserSkillsResponse`), and SQL constants.
5. **`src/api/main.py`**: wire `POST /profile/resume`, `GET /profile/resume`, `DELETE /profile/resume`, and `GET /profile/skills` with `Depends(get_current_user)` and `Depends(get_db)`. Leave `/search`, `/skills`, `/stats`, and `/auth/*` untouched.
6. **`scripts/cleanup_resumes.py`** (new) & **`.github/workflows/cleanup_resumes.yml`** (new): daily cleanup at `21:30 UTC` (`03:00 IST`) deleting expired `resumes` rows only.

## Unit 2: Live migration, end-to-end verification & test report
1. Run `python scripts/migrate_resumes.py` twice against Postgres to verify idempotency.
2. Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command and verify end-to-end using a real generated in-memory PDF:
   - Upload PDF (`retention_days` default `10`) → query `resumes` (1 row, `expires_at` ~10 days out) and `user_skills` (filled).
   - Re-upload PDF (`retention_days=30`) → query `resumes` (still 1 row, refreshed expiry ~30 days out) and `user_skills` (replaced).
   - Force `resumes.expires_at = NOW() - INTERVAL '1 day'` → run `scripts/cleanup_resumes.py` → confirm `resumes` deleted (`0` rows) while `user_skills` remains intact (`GET /profile/skills` returns skills, `GET /profile/resume` returns `404`).
   - Re-upload, then call `DELETE /profile/resume` → confirm both `resumes` and `user_skills` are `0` rows for that user and response says a new resume is needed.
   - Stop server cleanly.
3. Run bare `.\.venv\Scripts\pytest.exe -v` and write `guide-docs/build/test-report.md` quoting all real outputs (red, green, migration x2, upload/re-upload/cleanup/delete DB queries).

## What we will NOT do
- Do not modify `/search`, `/skills`, `/stats`, or `/auth/*`, or any existing Phase 0–8 test files.
- Do not build job-to-resume matching scores, email alerts, or Streamlit profile pages (later phases).
- Do not log PDF text, raw PDF bytes, passwords, tokens, or `DATABASE_URL`.
- Do not commit `.env` or use `localhost`.
