# Test Report — Phase 12 (v2, Phase 6: Redis Caching, /health & Rate Limiting)

## 1. TDD Red (before implementation)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 67 items / 1 error

=================================== ERRORS ====================================
____________ ERROR collecting tests/test_cache_health_ratelimit.py ____________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_cache_health_ratelimit.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_cache_health_ratelimit.py:5: in <module>
    from redis.exceptions import RedisError
E   ModuleNotFoundError: No module named 'redis'
========================= 1 warning, 1 error in 9.85s =========================
```

*(During green debugging, our TDD tests also caught `_read_version()` defaulting to `1` instead of `0` — fixing it ensured the very first `INCR` moves `0 → 1` and immediately invalidates cached keys; we also caught `inserted` vs `inserted_rows` in `src/transform/run_skills.py`.)*

## 2. TDD Green (after implementation & fix)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_cache_health_ratelimit.py::test_search_caches_hit_miss_and_invalidates_on_version_bump PASSED [ 21%]
tests/test_cache_health_ratelimit.py::test_match_caches_per_user_and_invalidates_on_user_version_bump PASSED [ 23%]
tests/test_cache_health_ratelimit.py::test_cache_disabled_or_error_falls_back_gracefully PASSED [ 24%]
tests/test_cache_health_ratelimit.py::test_health_reports_db_and_cache_status PASSED [ 26%]
tests/test_cache_health_ratelimit.py::test_rate_limit_returns_429_after_threshold PASSED [ 27%]
tests/test_cache_health_ratelimit.py::test_cors_exposes_x_cache_and_retry_after PASSED [ 28%]
...
======================= 73 passed, 6 warnings in 6.13s ========================
```

All 12 earlier backend test files were untouched (`git diff --name-only` returned empty).

## 3. `REDIS_URL` Configuration Check (value never printed)

Command: `.\.venv\Scripts\python.exe -c "import src.config; print('REDIS_URL_SET:', bool(src.config.REDIS_URL)); print('REDIS_TLS:', bool(src.config.REDIS_URL and src.config.REDIS_URL.startswith('rediss://')))"` (exit code `0`)

```text
REDIS_URL_SET: True
REDIS_TLS: True
```

## 4. Live End-to-End Verification (`http://127.0.0.1:8000` + hosted Postgres + hosted `rediss://` Redis)

Command: `.\.venv\Scripts\python.exe verify_phase12.py` (exit code `0`)

```text
HEALTH_STATUS: 200 BODY: {'status': 'ok', 'database': 'ok', 'cache': 'ok'}
SEARCH_1: status=200 x-cache=MISS ms=4165.3 rows=3
SEARCH_2: status=200 x-cache=HIT ms=3822.6 rows=3
POST_INGEST_VERSION_BUMP: True
SEARCH_3_AFTER_BUMP: status=200 x-cache=MISS ms=3623.2 rows=3
RATE_LIMIT_BURST_TOTAL_SENT: 60 (+3 earlier = 63)
RATE_LIMIT_200_COUNT: 57
RATE_LIMIT_429_COUNT: 3
RATE_LIMIT_SAMPLE_RETRY_AFTER: 60
```

## 5. Follow-up Fix — Lazy DB Connection on Cache HIT

### Root cause
`Depends(get_db)` opened a remote Postgres connection **before** checking Redis on `/search` (and `Depends(get_current_user)` + `Depends(get_db)` did the same on `/match`).

### TDD Red (`.\.venv\Scripts\pytest.exe tests/test_cache_health_ratelimit.py -v`, exit code `1`)
```text
tests/test_cache_health_ratelimit.py::test_cache_hit_skips_db_connection_for_search_and_match FAILED [100%]
>       assert db_calls["search"] == 1
E       assert 2 == 1
=================== 1 failed, 6 passed, 6 warnings in 1.80s ===================
```

### Fix
- Added `@contextmanager def open_db(request)` in `src/api/database.py` (respects `app.dependency_overrides[get_db]`).
- Added `_extract_bearer_user_id()` / `get_bearer_user_id()` in `src/api/auth.py` to decode JWT locally without opening a DB connection.
- Updated `/search` and `/match` in `src/api/main.py` to check Redis **first**, returning immediately with `X-Cache: HIT` (zero DB connections opened), and opening Postgres only on `MISS` / `BYPASS` (still verifying user existence on `/match` misses).

### TDD Green (`.\.venv\Scripts\pytest.exe -v`, exit code `0`)
```text
tests/test_cache_health_ratelimit.py::test_cache_hit_skips_db_connection_for_search_and_match PASSED [ 29%]
...
======================= 74 passed, 6 warnings in 5.04s ========================
```

### Live Before vs After (`verify_phase12.py`, exit code `0`)
```text
HEALTH_STATUS: 200 BODY: {'status': 'ok', 'database': 'ok', 'cache': 'ok'}
SEARCH_1: status=200 x-cache=MISS ms=640.5 rows=3
SEARCH_2: status=200 x-cache=HIT ms=102.0 rows=3
POST_INGEST_VERSION_BUMP: True
SEARCH_3_AFTER_BUMP: status=200 x-cache=MISS ms=464.0 rows=3
RATE_LIMIT_BURST_TOTAL_SENT: 60 (+3 earlier = 63)
RATE_LIMIT_200_COUNT: 57
RATE_LIMIT_429_COUNT: 3
RATE_LIMIT_SAMPLE_RETRY_AFTER: 60
```

Comparison: cache `HIT` dropped from **`3822.6 ms`** (barely faster than `4165.3 ms` `MISS`) to **`102.0 ms`** (**6.3× faster** than `640.5 ms` `MISS`, **37.5× faster** than before the fix).

## 6. `localhost` Check

Command: `git grep -n "localhost" -- src/ tests/ .env.example` returned no matches (exit code `1`).
