# Requirements — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

## Goal
Let signed-in users upload a PDF resume, extract their skills into `user_skills` with the existing extractor, control a 10- or 30-day retention window, delete everything on demand, and automatically purge expired PDF bytes daily without removing extracted skills.

## Functional Requirements (each tested once)

- **R1 — Schema & migration:** Add `resumes(id BIGSERIAL PRIMARY KEY, user_id BIGINT UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE, file_name TEXT NOT NULL, file_bytes BYTEA NOT NULL, uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), expires_at TIMESTAMPTZ NOT NULL)` and `user_skills(user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE, skill TEXT NOT NULL, PRIMARY KEY (user_id, skill))` to `sql/001_schema.sql`, plus idempotent `sql/005_resumes.sql` and `scripts/migrate_resumes.py`.
  - *Test:* Migration SQL unit test checks both tables, `UNIQUE`, `BYTEA`, `ON DELETE CASCADE`, and primary key; live run applies `migrate_resumes.py` twice cleanly.
- **R2 — `POST /profile/resume` (auth, multipart):** Accepts a PDF only (`extension` or `application/pdf` content type, `%PDF-` header bytes, valid `pypdf` parse — `400` otherwise), max `5 MB` (`413` if larger), and form field `retention_days` (`10` or `30`, default `10`, `422` otherwise). Extracts text with `pypdf`, matches skills with `src.transform.skills.extract_skills()`, upserts the single `resumes` row (`expires_at = NOW() + retention_days`), and **replaces** the user's `user_skills` in the same transaction. If extracted text is blank, still returns `200` with `skills_count: 0` and `"message": "No text found — it may be a scanned PDF."`.
  - *Test:* `TestClient` tests cover valid upload (10-day default and 30-day), re-upload replacing skills/expiry, blank-text PDF message, non-PDF / bad magic bytes (`400`), corrupt PDF (`400`), >5 MB (`413`), invalid `retention_days` (`422`), and missing auth (`401`).
- **R3 — `GET /profile/resume` (auth):** Returns metadata only (`file_name`, `uploaded_at`, `expires_at`, `skills_count`) — never `file_bytes`. Returns `404 Not Found` (`"No resume on file. Upload a PDF resume."`) when none exists.
  - *Test:* `TestClient` tests verify metadata excludes `file_bytes` and returns `404` when missing or `401` without auth.
- **R4 — `DELETE /profile/resume` (auth):** Deletes both the user's `resumes` row and `user_skills` rows inside one transaction and returns a message stating a new resume is needed.
  - *Test:* `TestClient` test verifies both deletes run and message states a new resume is needed; live check verifies both tables emptied for the user.
- **R5 — `GET /profile/skills` (auth):** Returns the user's sorted `skills` list from `user_skills` (still available even after the resume expires and is cleaned up).
  - *Test:* `TestClient` test verifies skills returned with `200` even with no `resumes` row; `401` without auth.
- **R6 — Daily cleanup (`scripts/cleanup_resumes.py` & `.github/workflows/cleanup_resumes.yml`):** Executes `DELETE FROM resumes WHERE expires_at < NOW()` (leaves `user_skills` untouched) and prints deleted row count. Scheduled daily at `21:30 UTC` (`03:00 IST`, `cron: "30 21 * * *"`) plus `workflow_dispatch`, using `secrets.DATABASE_URL`.
  - *Test:* Unit test verifies SQL only deletes expired `resumes` (not `user_skills`) and workflow YAML contains schedule, `workflow_dispatch`, secret, and script; live DB test confirms an expired resume row is deleted while `user_skills` remains intact.

## Guardrails (what must never happen)
1. **Never return PDF bytes or log resume text / secrets:** Enforced by Pydantic metadata models (`ResumeMetadata`), never selecting `file_bytes` in `GET /profile/resume`, and zero logging of PDF text or `DATABASE_URL`.
2. **Never leave `user_skills` deleted by scheduled cleanup:** Enforced by `cleanup_resumes.py` touching only `resumes WHERE expires_at < NOW()`.
3. **Never allow unauthenticated `/profile/*` access:** Enforced by `Depends(get_current_user)` on all four endpoints.
4. **Never break existing routes or use `localhost`:** Leave `/search`, `/skills`, `/stats`, and `/auth/*` untouched; always use `127.0.0.1`.
