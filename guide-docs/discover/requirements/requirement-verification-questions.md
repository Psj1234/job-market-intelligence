# Requirement Verification Questions — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

Please fill in `[Answer]:` under each question (e.g. `A`, `B`, or your own note).

## Assumptions I am making
1. Existing `/search`, `/skills`, and `/stats` endpoints stay completely public and unchanged in behaviour.
2. `JWT_SECRET` will be added to `.env.example` (blank) and read in `src/config.py` from `.env`; I will never read, print, or commit `.env`.
3. `passwords`, `password_hash`, `access_token`, and `JWT_SECRET` are never logged, returned in error messages, or printed to console/audit files (`GET /auth/me` returns only `id`, `email`, `created_at`).
4. Passwords shorter than 8 characters are rejected with HTTP `422` (FastAPI/Pydantic validation) before touching the database.
5. JWT tokens use `sub` = stringified `user.id`, `iat`, and `exp` = `iat + 24 hours` (UTC).
6. Local end-to-end `curl` verification runs against `http://127.0.0.1:8000` (never `localhost`), and automated unit tests use FastAPI `TestClient` with a mocked database dependency so `pytest` needs no live Postgres.

---

## Q1. Which password hashing library should we use?
- **A (Recommended):** `bcrypt` directly (`bcrypt.hashpw` / `bcrypt.checkpw`). *(Recommended because `passlib` has known incompatibilities with newer `bcrypt` versions and Python 3.14, while `bcrypt` directly is simple, standard, and has zero wrapper bugs.)*
- **B:** `passlib[bcrypt]` pinned to an older `bcrypt<4.1`.
- **C:** `argon2-cffi` instead of bcrypt.
- **D:** Stdlib `hashlib.scrypt` instead of bcrypt.
- **Other (please describe):**

[Answer]: A

---

## Q2. Which JWT library and signing algorithm should we use?
- **A (Recommended):** `PyJWT` with `HS256` (symmetric HMAC using `JWT_SECRET`). *(Recommended because `PyJWT` is lightweight, actively maintained, and standard for single-service FastAPI APIs using a shared `JWT_SECRET`.)*
- **B:** `python-jose[cryptography]` with `HS256`.
- **C:** `authlib` with `HS256`.
- **D:** Custom HMAC-SHA256 signed token without a JWT library.
- **Other (please describe):**

[Answer]: A

---

## Q3. How should we validate and normalise email addresses?
- **A (Recommended):** Trim whitespace, lowercase the email, and check a simple regex (`^[^@\s]+@[^@\s]+\.[^@\s]+$`) inside Pydantic validation. *(Recommended because it prevents duplicate accounts like `User@Example.com` vs `user@example.com` without adding an extra `email-validator` dependency.)*
- **B:** Add `pydantic[email]` / `email-validator` and lowercase + trim.
- **C:** Store emails exactly as typed (case-sensitive) with a simple format check.
- **D:** Accept any non-empty string for `email`.
- **Other (please describe):**

[Answer]: A

---

## Q4. What should happen when `JWT_SECRET` is missing or empty?
- **A (Recommended):** Raise a clear `RuntimeError("JWT_SECRET must be set in .env")` when creating or verifying a token. *(Recommended because failing loudly prevents accidentally signing tokens with a blank or hardcoded secret, while keeping public endpoints and import-time `pytest` working.)*
- **B:** Auto-generate a random secret in memory on startup.
- **C:** Use a hardcoded default secret like `"dev-secret"`.
- **D:** Refuse to import `src/api/main.py` at startup if `JWT_SECRET` is missing.
- **Other (please describe):**

[Answer]: A

---

## Q5. What should `POST /auth/signup` return, and what status code for duplicate emails?
- **A (Recommended):** Return `201 Created` with `{id, email, created_at}` (no `password_hash`), and `409 Conflict` for duplicate emails. *(Recommended because `201`/`409` are standard REST codes and separating signup from login matches the `signup → login → /auth/me` flow.)*
- **B:** Return `200 OK` with `{id, email, created_at}`, and `400 Bad Request` for duplicates.
- **C:** Return `201 Created` with `{access_token, token_type: "bearer"}`, and `409 Conflict` for duplicates.
- **D:** Return `200 OK` with `{message: "created"}`, and `422` for duplicates.
- **Other (please describe):**

[Answer]: A

---

## Q6. How should we create the `users` table in Postgres?
- **A (Recommended):** Add `CREATE TABLE IF NOT EXISTS users (...)` to `sql/001_schema.sql` **and** add `sql/004_users.sql` + `scripts/migrate_users.py` (idempotent). *(Recommended because it keeps fresh installs complete via `001_schema.sql` and matches Phase 7's safe migration pattern for the existing live database.)*
- **B:** Add `users` to `sql/001_schema.sql` only and re-run `scripts/setup_db.py`.
- **C:** Add `sql/004_users.sql` only and apply it manually in SQL Editor.
- **D:** Introduce Alembic migrations now.
- **Other (please describe):**

[Answer]: A
