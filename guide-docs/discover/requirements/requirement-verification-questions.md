# Requirement Verification Questions — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

Please fill in `[Answer]:` under each question (e.g. `A`, `B`, or your own note).

## Assumptions I am making
1. All four `/profile/*` endpoints require a valid JWT via `Depends(get_current_user)`; existing `/search`, `/skills`, `/stats`, and `/auth/*` endpoints stay unchanged.
2. `resumes.user_id` has a `UNIQUE` constraint and `ON DELETE CASCADE` to `users(id)` so each user can have at most one resume row, enforced by the database.
3. `POST /profile/resume` reads at most `5 MB + 1 byte` (5,242,880 bytes max) and rejects `retention_days` values other than `10` or `30` with HTTP `422`.
4. Resume text, raw PDF bytes, and `DATABASE_URL` are never logged, printed, or returned by any endpoint.
5. `pypdf` will be added to `requirements.txt` and installed into `.venv` to parse PDF text using the existing `extract_skills()` function in `src/transform/skills.py`.
6. Tests will generate tiny valid in-memory PDFs (or patch the parser for error cases) and use `TestClient` with a mocked DB, while live verification uses `127.0.0.1:8000` (never `localhost`) and Postgres.

---

## Q1. How strictly should we validate that an uploaded file is a PDF?
- **A (Recommended):** Check all three: `.pdf` filename extension (or `application/pdf` content type), `%PDF-` header magic bytes (`400` if not a PDF), size `<= 5 MB` (`413` if too large), and catch `pypdf` parse errors (`400`). *(Recommended because checking magic bytes stops someone from renaming a `.txt` or `.exe` to `.pdf`, while clear `400`/`413` codes explain the failure.)*
- **B:** Check `content_type == "application/pdf"` and size `<= 5 MB` only.
- **C:** Check `.pdf` file extension and size `<= 5 MB` only.
- **D:** Try parsing with `pypdf` without checking extension, content type, or magic bytes.
- **Other (please describe):**

[Answer]: A

---

## Q2. On a resume re-upload, how should `user_skills` be updated?
- **A (Recommended):** Replace the user's `user_skills` rows inside the same transaction (delete old rows for that user, insert skills extracted from the new PDF). *(Recommended because `user_skills` should accurately reflect the user's latest resume rather than keeping stale skills from an older upload.)*
- **B:** Merge new skills into existing `user_skills` (`ON CONFLICT DO NOTHING`) and never remove old skills on re-upload.
- **C:** Only update `user_skills` if the new PDF has more skills than before.
- **D:** Leave `user_skills` untouched if rows already exist.
- **Other (please describe):**

[Answer]: A

---

## Q3. What if a valid PDF contains zero recognisable skills from our 24-skill list?
- **A (Recommended):** Still store the `resumes` row, replace `user_skills` with an empty set, and return `200` with `skills_count: 0` (no error). *(Recommended because a scanned PDF or non-tech resume is still a valid upload, and `GET /profile/resume` / `GET /profile/skills` clearly show `0` skills.)*
- **B:** Reject the upload with `400 Bad Request` and do not store the resume.
- **C:** Store the resume row but keep the user's previous `user_skills`.
- **D:** Reject only if extracted PDF text is completely blank; accept non-blank PDFs with 0 skills.
- **Other (please describe):**

[Answer]: A, return a short message alongside 200 when the extracted text is blank (e.g. "no text found — it may be a scanned PDF"), so the user knows why skills are 0.

---

## Q4. How should the daily cleanup workflow run?
- **A (Recommended):** Add `scripts/cleanup_resumes.py` (executes `DELETE FROM resumes WHERE expires_at < NOW()` and prints the deleted row count) and run it from `.github/workflows/cleanup_resumes.yml` daily at `21:30 UTC` (`03:00 IST`, `cron: "30 21 * * *"`) plus `workflow_dispatch`. *(Recommended because a Python script is directly unit-testable, runnable locally without `psql`, and matches our existing `weekly_ingest.yml` pattern.)*
- **B:** Run `psql "$DATABASE_URL" -c "DELETE FROM resumes WHERE expires_at < NOW();"` inline in the workflow.
- **C:** Schedule at midnight UTC (`cron: "0 0 * * *"`) with an inline Python one-liner.
- **D:** Run cleanup automatically inside `GET /profile/resume` instead of a GitHub Actions workflow.
- **Other (please describe):**

[Answer]: A

---

## Q5. What should `GET /profile/resume` return when a user has no active resume (never uploaded, deleted, or expired & cleaned up)?
- **A (Recommended):** Return `404 Not Found` with `{"detail": "No resume on file. Upload a PDF resume."}`. *(Recommended because `404` is standard REST when a resource doesn't exist and matches the "new resume is needed" UX.)*
- **B:** Return `200 OK` with `{"file_name": null, "uploaded_at": null, "expires_at": null, "skills_count": 0}`.
- **C:** Return `204 No Content`.
- **D:** Return `200 OK` with `{"status": "missing", "skills_count": <n>}`.
- **Other (please describe):**

[Answer]: A

---

## Q6. How should we structure the database migration for `resumes` and `user_skills`?
- **A (Recommended):** Add both tables to `sql/001_schema.sql` **and** create idempotent `sql/005_resumes.sql` + `scripts/migrate_resumes.py`. *(Recommended because it keeps fresh installs complete via `001_schema.sql` and matches Phases 7 & 8's safe migration pattern for the live Neon DB.)*
- **B:** Add both tables to `sql/001_schema.sql` only and re-run `scripts/setup_db.py`.
- **C:** Create `sql/005_resumes.sql` only and apply manually in SQL Editor.
- **D:** Introduce Alembic migrations now.
- **Other (please describe):**

[Answer]: A
