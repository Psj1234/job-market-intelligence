# Code Generation Plan — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

Each step will be checked off as it runs in Stage 6 (Code and test run). New tests are written and run **before** the code they check (red, then green), using bare `pytest`.

## Unit 1: Dependencies, schema, config, auth module & API routes (TDD)
- [x] **Step 1 (TDD — Red):** Create `tests/test_auth.py` testing:
  - `hash_password` / `verify_password` (`bcrypt` hash differs from plain password; valid/wrong password checks)
  - `create_access_token` / `decode_access_token` (HS256 round-trip, 24-hour expiry, `RuntimeError` when `JWT_SECRET` is unset)
  - `POST /auth/signup` (creates user `201` with normalised email and no `password_hash`; rejects duplicate email `409`, short password `< 8` chars `422`, invalid email `422`)
  - `POST /auth/login` (returns `200` `{"access_token", "token_type": "bearer"}` on valid password; returns `401` on wrong password or unknown email)
  - `GET /auth/me` & `get_current_user` (returns `200` user profile for valid bearer token; returns `401` for missing header, invalid token, bad signature, or expired token)
  - Existing `/search`, `/skills`, and `/stats` remain accessible (`200`) without auth
  - `sql/004_users.sql` defines `CREATE TABLE IF NOT EXISTS users` with `id`, `email`, `password_hash`, `created_at`
  Run `.\.venv\Scripts\pytest.exe` and quote the real failing output.
- [x] **Step 2:** Update `requirements.txt` adding `bcrypt` and `PyJWT`, and install them in `.venv`.
- [x] **Step 3:** Add blank `JWT_SECRET=` to `.env.example` and expose `JWT_SECRET = os.getenv("JWT_SECRET") or None` in `src/config.py` (never read/modify `.env`).
- [x] **Step 4:** Add `CREATE TABLE IF NOT EXISTS users (...)` to `sql/001_schema.sql`, create `sql/004_users.sql` and `scripts/migrate_users.py` (idempotent).
- [x] **Step 5:** Create `src/api/auth.py` implementing bcrypt helpers, HS256 JWT helpers (24h expiry, failing loudly if `JWT_SECRET` is unset), email normalisation/validation, Pydantic schemas (`UserOut`, `SignupRequest`, `LoginRequest`, `TokenResponse`), and `get_current_user` dependency.
- [x] **Step 6:** Wire `POST /auth/signup`, `POST /auth/login`, and `GET /auth/me` into `src/api/main.py` without changing `/search`, `/skills`, or `/stats`.
- [x] **Step 7 (TDD — Green):** Run bare `.\.venv\Scripts\pytest.exe -v` and confirm every test passes (existing Phase 0–7 test files untouched).

## Unit 2: Live migration, `curl` end-to-end verification & test report
- [x] **Step 8:** Run `.\.venv\Scripts\python.exe scripts/migrate_users.py` **twice** against Postgres to verify idempotency.
- [x] **Step 9:** Start `uvicorn src.api.main:app --host 127.0.0.1 --port 8000` in one command, run `curl` checks (`signup` → `login` → `/auth/me`, wrong password `401`, bad token `401` — masking any raw token value before printing), then stop the server.
- [x] **Step 10:** Verify `SELECT email, password_hash <> '<plain>' AS is_hashed FROM users` against Postgres (never printing the password or full hash), clean up any smoke-test user only if requested (keep the new test user so the student can verify it by hand), check for `localhost`, and write `guide-docs/build/test-report.md` quoting all real outputs.

## Success criteria mapped to steps
1. `signup → login → /auth/me` works end to end (curl output) → **Step 9**
2. Wrong password returns `401`; bad token returns `401` → **Step 7, Step 9**
3. `SELECT email FROM users` shows the new user, and `password_hash` is not the plain password → **Step 10**
4. `pytest` passes → **Step 7**
5. Test report quotes each new test failing before code and passing after (red, then green) → **Step 1, Step 7, Step 10**
