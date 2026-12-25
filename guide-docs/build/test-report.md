# Test Report — Phase 0 (Setup)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_config.py` before `src/config.py`)

Command: `.\.venv\Scripts\python.exe -m pytest` (exit code 1)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 0 items / 1 error

=================================== ERRORS ====================================
____________________ ERROR collecting tests/test_config.py ____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_config.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_config.py:1: in <module>
    import src.config
E   ModuleNotFoundError: No module named 'src'
=========================== short test summary info ===========================
ERROR tests/test_config.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 0.22s ===============================
```

## 2. TDD Green (`tests/test_config.py` after `src/__init__.py` and `src/config.py`)

Command: `.\.venv\Scripts\python.exe -m pytest` (exit code 0)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 1 item

tests\test_config.py .                                                   [100%]

============================== 1 passed in 0.05s ==============================
```

Command: `.\.venv\Scripts\python.exe -c "import src.config"` (exit code 0)

```text
import src.config OK
```

## 3. Docker Postgres startup

Command: `docker compose up -d --wait db` (exit code 0)

```text
 Container job-market-intelligence-db-1 Starting 
 Container job-market-intelligence-db-1 Started 
 Container job-market-intelligence-db-1 Waiting 
 Container job-market-intelligence-db-1 Healthy 
```

## 4. Schema setup run twice (idempotency)

Command: `.\.venv\Scripts\python.exe scripts/setup_db.py` (twice, exit code 0)

```text
---RUN 1---
Schema applied from 001_schema.sql.
Tables in public schema: job_skills, raw_jobs
---RUN 2---
Schema applied from 001_schema.sql.
Tables in public schema: job_skills, raw_jobs
```

## 5. Table & index verification (`psql`)

Command: `docker compose exec -T db psql -U postgres -d jobmarket -c "\dt" -c "\d raw_jobs" -c "\d job_skills"` (exit code 0)

```text
           List of relations
 Schema |    Name    | Type  |  Owner   
--------+------------+-------+----------
 public | job_skills | table | postgres
 public | raw_jobs   | table | postgres
(2 rows)

                                        Table "public.raw_jobs"
    Column     |           Type           | Collation | Nullable |               Default                
---------------+--------------------------+-----------+----------+--------------------------------------
 id            | bigint                   |           | not null | nextval('raw_jobs_id_seq'::regclass)
 source        | text                     |           | not null | 
 source_job_id | text                     |           | not null | 
 title         | text                     |           |          | 
 company       | text                     |           |          | 
 location      | text                     |           |          | 
 description   | text                     |           |          | 
 salary_min    | numeric                  |           |          | 
 salary_max    | numeric                  |           |          | 
 category      | text                     |           |          | 
 posted_at     | timestamp with time zone |           |          | 
 url           | text                     |           |          | 
 fetched_at    | timestamp with time zone |           |          | now()
Indexes:
    "raw_jobs_pkey" PRIMARY KEY, btree (id)
    "raw_jobs_source_source_job_id_key" UNIQUE CONSTRAINT, btree (source, source_job_id)
Referenced by:
    TABLE "job_skills" CONSTRAINT "job_skills_job_id_fkey" FOREIGN KEY (job_id) REFERENCES raw_jobs(id) ON DELETE CASCADE

            Table "public.job_skills"
 Column |  Type  | Collation | Nullable | Default 
--------+--------+-----------+----------+---------
 job_id | bigint |           | not null | 
 skill  | text   |           | not null | 
Indexes:
    "job_skills_pkey" PRIMARY KEY, btree (job_id, skill)
    "idx_job_skills_skill" btree (skill)
Foreign-key constraints:
    "job_skills_job_id_fkey" FOREIGN KEY (job_id) REFERENCES raw_jobs(id) ON DELETE CASCADE
```

## 6. Final `pytest` run

Command: `.\.venv\Scripts\python.exe -m pytest` (exit code 0)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 1 item

tests\test_config.py .                                                   [100%]

============================== 1 passed in 0.04s ==============================
```

## 7. Bare `pytest` fix (`tests/__init__.py`)

### Before fix (reproduced student error)

Command: `.\.venv\Scripts\pytest.exe`

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 0 items / 1 error

=================================== ERRORS ====================================
____________________ ERROR collecting tests/test_config.py ____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_config.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_config.py:1: in <module>
    import src.config
E   ModuleNotFoundError: No module named 'src'
=========================== short test summary info ===========================
ERROR tests/test_config.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 0.77s ===============================
```

### After adding empty `tests/__init__.py`

Command: `.\.venv\Scripts\pytest.exe` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 1 item

tests\test_config.py .                                                   [100%]

============================== 1 passed in 0.24s ==============================
```

Command: `.\.venv\Scripts\python.exe -m pytest` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 1 item

tests\test_config.py .                                                   [100%]

============================== 1 passed in 0.20s ==============================
```
