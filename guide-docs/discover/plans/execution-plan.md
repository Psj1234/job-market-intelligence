# Execution Plan — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

## Unit 1: Dependencies, schema, config, auth module & API routes (TDD)
Files to add or change, in order:
1. **`tests/test_auth.py`** (new, written first for TDD Red):
   - `test_hash_and_verify_password`: bcrypt hash != plain password; matching password passes; wrong password fails.
   - `test_create_and_decode_access_token`: HS256 JWT round-trip preserves `sub`, sets `exp` to ~24 hours after `iat`, and raises `RuntimeError` when `JWT_SECRET` is unset.
   - `test_signup_creates_user_and_normalises_email`: `POST /auth/signup` trims/lowercases email, returns `201` with `{id, email, created_at}` (no `password_hash`).
   - `test_signup_rejects_duplicate_short_password_and_bad_email`: `409` on duplicate email, `422` on password < 8 chars, `422` on invalid email.
   - `test_login_returns_bearer_token_and_rejects_wrong_password`: `POST /auth/login` returns `200` `{"access_token": ..., "token_type": "bearer"}` on valid credentials and `401` on wrong password / unknown email.
   - `test_auth_me_requires_valid_bearer_token`: `GET /auth/me` returns `200` with `{id, email, created_at}` for a valid token, and `401` for missing header, malformed token, bad signature, or expired token.
   - `test_public_endpoints_remain_accessible_without_auth`: `/search`, `/skills`, `/stats` still return `200` with no `Authorization` header.
   - `test_users_migration_sql_is_idempotent`: `sql/004_users.sql` contains `CREATE TABLE IF NOT EXISTS users` and required columns (`id`, `email`, `password_hash`, `created_at`).
2. **`requirements.txt`** & `.venv` install: add `bcrypt` and `PyJWT`.
3. **`.env.example`**: add blank `JWT_SECRET=` line (never touch `.env`).
4. **`src/config.py`**: expose `JWT_SECRET = os.getenv("JWT_SECRET") or None`.
5. **`sql/001_schema.sql`** & **`sql/004_users.sql`** (new) & **`scripts/migrate_users.py`** (new): idempotent `users` table migration.
6. **`src/api/auth.py`** (new): `hash_password`, `verify_password`, `create_access_token`, `decode_access_token`, `normalise_email`, `UserOut`, `SignupRequest`, `LoginRequest`, `TokenResponse`, and `get_current_user` dependency reading `Authorization: Bearer`.
7. **`src/api/main.py`**: wire `POST /auth/signup`, `POST /auth/login`, and `GET /auth/me` using `get_db` and `get_current_user` (leaving `/search`, `/skills`, and `/stats` untouched).

## Unit 2: Live migration, end-to-end `curl` verification & test report
1. Run `python scripts/migrate_users.py` twice against Postgres to verify idempotency.
2. Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command, run `curl` checks for:
   - `POST /auth/signup` (201)
   - `POST /auth/login` (200 bearer token — do not print the raw token value in full)
   - `GET /auth/me` with token (200)
   - `POST /auth/login` wrong password (401)
   - `GET /auth/me` bad token (401)
   Then stop the server.
3. Query Postgres: `SELECT email, password_hash <> '<plain>' AS is_hashed FROM users WHERE email = ...` (confirming user exists and `password_hash` is not plain text, without printing the password).
4. Run bare `pytest -v` and record all real red/green/live outputs in `guide-docs/build/test-report.md`.

## What we will NOT do
- Do not modify or require auth on `/search`, `/skills`, or `/stats`.
- Do not build saved jobs, alerts, password reset, email verification, refresh tokens, or Streamlit login UI (later phases).
- Do not open, print, or commit `.env`, plain passwords, `password_hash`, `access_token`, or `JWT_SECRET`.
- Do not touch any existing test files (`tests/test_api.py`, etc.).
