# Requirements — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

## Goal
Add user accounts to the FastAPI service so later phases can tie saved items or alerts to a signed-in person, while keeping existing market-data endpoints public.

## Functional Requirements (each tested once)

- **R1 — `users` table and migration:** Add `users(id BIGSERIAL PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW())` to `sql/001_schema.sql` and idempotent `sql/004_users.sql` applied by `scripts/migrate_users.py`.
  - *Test:* Migration SQL check verifies `CREATE TABLE IF NOT EXISTS users` and required columns; live Postgres run applies `migrate_users.py` twice cleanly and confirms `SELECT email FROM users` works and `password_hash` is not the plain password.
- **R2 — Password hashing & JWT helpers (`src/api/auth.py`):** Hash and verify passwords with `bcrypt` directly (`hash_password`, `verify_password`). Sign/decode HS256 JWTs with `PyJWT` using `JWT_SECRET` from `src/config.py` (added blank to `.env.example`), with claims `sub` (stringified `user.id`), `iat`, and `exp` = `iat + 24 hours`.
  - *Test:* Unit tests verify hash != plain password, valid/wrong password checks, 24-hour expiry, and `RuntimeError` when `JWT_SECRET` is unset.
- **R3 — `POST /auth/signup {email, password}`:** Trim and lowercase email with simple regex validation (`^[^@\s]+@[^@\s]+\.[^@\s]+$`); reject passwords shorter than 8 characters (`422`) and duplicate emails (`409 Conflict`). Return `201 Created` with `{id, email, created_at}`.
  - *Test:* `TestClient` tests cover valid signup (`201`), duplicate email (`409`), short password (`422`), and invalid email (`422`), confirming `password_hash` is absent from responses.
- **R4 — `POST /auth/login {email, password}`:** Verify password via `bcrypt`; return `{"access_token": "...", "token_type": "bearer"}` on success or `401 Unauthorized` on unknown email / wrong password.
  - *Test:* `TestClient` tests cover valid login (`200` with bearer token) and wrong password / unknown email (`401`).
- **R5 — `get_current_user` & `GET /auth/me`:** FastAPI dependency `get_current_user` reads `Authorization: Bearer <token>`, decodes the JWT, loads the user by `id`, and raises `401` if the header, token, expiry, or user is missing/invalid. `GET /auth/me` returns `{id, email, created_at}`.
  - *Test:* `TestClient` tests cover valid token (`200`), missing token (`401`), and invalid/expired token (`401`); live `curl` verifies `signup → login → /auth/me` on `http://127.0.0.1:8000`.

## Guardrails (what must never happen)
1. **No auth on existing routes:** `/search`, `/skills`, and `/stats` remain public and untouched. Enforced by leaving their signatures without `Depends(get_current_user)` and keeping all 7 existing `tests/test_api.py` tests passing.
2. **Never store, return, or log plain passwords, hashes, tokens, or `JWT_SECRET`:** Enforced by Pydantic response model `UserOut(id, email, created_at)`, bcrypt hashing before DB insert, and no auth-value logging or prints.
3. **Never sign or verify with a blank or hardcoded secret:** Enforced by raising `RuntimeError("JWT_SECRET must be set in .env")` when `JWT_SECRET` is empty.
4. **No `localhost`:** All commands and docs use `127.0.0.1`.
