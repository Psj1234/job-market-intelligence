# Test Report — Phase 8 (v2, Phase 2: User Accounts & JWT Auth)

## 1. TDD Red (before implementation)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 42 items / 1 error

=================================== ERRORS ====================================
_____________________ ERROR collecting tests/test_auth.py _____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_auth.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_auth.py:9: in <module>
    from src.api import auth
E   ImportError: cannot import name 'auth' from 'src.api' (D:\vs\projects\job-market-intelligence\src\api\__init__.py)
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\vs\projects\job-market-intelligence\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_auth.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
========================= 1 warning, 1 error in 3.27s =========================
```

## 2. TDD Green (after implementation)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_api.py::test_normalise_database_url_rewrites_postgres_schemes PASSED [  2%]
tests/test_api.py::test_search_returns_jobs_with_sorted_skills PASSED    [  4%]
tests/test_api.py::test_search_passes_city_and_limit_parameters PASSED   [  6%]
tests/test_api.py::test_search_returns_422_for_missing_or_empty_q PASSED [  8%]
tests/test_api.py::test_search_returns_422_for_invalid_limit PASSED      [ 10%]
tests/test_api.py::test_skills_with_and_without_city PASSED              [ 12%]
tests/test_api.py::test_stats_returns_market_summary PASSED              [ 14%]
tests/test_auth.py::test_hash_and_verify_password PASSED                 [ 16%]
tests/test_auth.py::test_create_and_decode_access_token PASSED           [ 18%]
tests/test_auth.py::test_signup_creates_user_and_normalises_email PASSED [ 20%]
tests/test_auth.py::test_signup_rejects_duplicate_short_password_and_bad_email PASSED [ 22%]
tests/test_auth.py::test_login_returns_bearer_token_and_rejects_wrong_password PASSED [ 24%]
tests/test_auth.py::test_auth_me_requires_valid_bearer_token PASSED      [ 26%]
tests/test_auth.py::test_public_endpoints_remain_accessible_without_auth PASSED [ 28%]
tests/test_auth.py::test_users_migration_sql_is_idempotent PASSED        [ 30%]
...
======================== 50 passed, 1 warning in 4.31s ========================
```

All 8 earlier test files were untouched (`git diff --name-only` returned empty).

## 3. Idempotent Migration (run twice) & `JWT_SECRET` Presence Check

Command: `.\.venv\Scripts\python.exe scripts/migrate_users.py; .\.venv\Scripts\python.exe scripts/migrate_users.py; .\.venv\Scripts\python.exe -c "import src.config; print('JWT_SECRET_SET:', bool(src.config.JWT_SECRET))"` (exit code `0`)

```text
Migration applied from 004_users.sql.
users row count: 0
Migration applied from 004_users.sql.
users row count: 0
JWT_SECRET_SET: True
```

## 4. End-to-End `curl` Checks (`http://127.0.0.1:8000`) & Postgres Verification

Command: `.\.venv\Scripts\python.exe verify_phase8.py` (starts `uvicorn` on `127.0.0.1:8000`, runs `curl.exe`, masks `access_token`, stops `uvicorn`, queries `users`; exit code `0`)

```text
CURL_SIGNUP_STATUS: 201
CURL_SIGNUP_BODY: {"id":1,"email":"student_phase8@example.com","created_at":"2026-12-29T12:58:22.041044Z"}
CURL_LOGIN_STATUS: 200
CURL_LOGIN_BODY: {"access_token": "<redacted>", "token_type": "bearer"}
CURL_ME_VALID_STATUS: 200
CURL_ME_VALID_BODY: {"id":1,"email":"student_phase8@example.com","created_at":"2026-12-29T12:58:22.041044Z"}
CURL_LOGIN_WRONG_PW_STATUS: 401
CURL_LOGIN_WRONG_PW_BODY: {"detail":"Invalid email or password."}
CURL_ME_BAD_TOKEN_STATUS: 401
CURL_ME_BAD_TOKEN_BODY: {"detail":"Invalid or missing authentication token."}
CURL_STATS_PUBLIC_STATUS: 200
DB_USER_ROW: {'email': 'student_phase8@example.com', 'is_hashed': True, 'hash_prefix': '$2b$'}
```

## 5. `localhost` Check

Command: `git grep -n "localhost" -- src/ scripts/ sql/ tests/ .env.example` returned no matches (exit code `1`).
