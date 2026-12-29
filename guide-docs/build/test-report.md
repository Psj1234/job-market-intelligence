# Test Report — Phase 9 (v2, Phase 3: Resume Upload, Retention & Daily Cleanup)

## 1. TDD Red (before implementation)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 50 items / 1 error

=================================== ERRORS ====================================
____________________ ERROR collecting tests/test_resume.py ____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_resume.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_resume.py:8: in <module>
    from scripts import cleanup_resumes
E   ImportError: cannot import name 'cleanup_resumes' from 'scripts' (unknown location)
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\vs\projects\job-market-intelligence\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_resume.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
========================= 1 warning, 1 error in 2.31s =========================
```

## 2. TDD Green (after implementation & warning cleanup refactor)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
tests/test_resume.py::test_extract_pdf_text_and_rejects_corrupt_bytes PASSED [ 59%]
tests/test_resume.py::test_upload_resume_parses_skills_and_sets_10_day_default PASSED [ 61%]
tests/test_resume.py::test_upload_resume_accepts_30_days_and_blank_text_message PASSED [ 62%]
tests/test_resume.py::test_upload_resume_rejects_non_pdf_large_file_bad_retention_and_no_auth PASSED [ 64%]
tests/test_resume.py::test_get_resume_metadata_never_returns_bytes_and_404_when_missing PASSED [ 66%]
tests/test_resume.py::test_delete_resume_removes_resume_and_skills PASSED [ 67%]
tests/test_resume.py::test_get_profile_skills_works_without_resume_row PASSED [ 69%]
tests/test_resume.py::test_cleanup_resumes_deletes_only_expired_resumes PASSED [ 71%]
tests/test_resume.py::test_resumes_migration_and_workflow_files PASSED   [ 72%]
...
======================== 59 passed, 1 warning in 4.35s ========================
```

All 9 earlier test files were untouched (`git diff --name-only` returned empty). Two Starlette deprecation constants (`HTTP_413_CONTENT_TOO_LARGE`, `HTTP_422_UNPROCESSABLE_CONTENT`) were updated while green.

## 3. Idempotent Migration (run twice)

Command: `.\.venv\Scripts\python.exe scripts/migrate_resumes.py; .\.venv\Scripts\python.exe scripts/migrate_resumes.py` (exit code `0`)

```text
Migration applied from 005_resumes.sql.
resumes row count: 0, user_skills row count: 0
Migration applied from 005_resumes.sql.
resumes row count: 0, user_skills row count: 0
```

## 4. End-to-End Upload, Re-upload, Cleanup & Delete (`http://127.0.0.1:8000`)

Command: `.\.venv\Scripts\python.exe verify_phase9.py` (exit code `0`; temporary smoke user cleaned up in `finally:`)

```text
UPLOAD_1_STATUS: 200 BODY: {'file_name': 'cv_v1.pdf', 'uploaded_at': '2026-12-29T16:57:16.354022Z', 'expires_at': '2027-01-08T16:57:16.354022Z', 'skills_count': 3, 'retention_days': 10, 'message': None}
DB_AFTER_UPLOAD_1_RESUMES: {'n': 1, 'file_name': 'cv_v1.pdf', 'days': 10}
DB_AFTER_UPLOAD_1_SKILLS: ['power bi', 'python', 'sql']
UPLOAD_2_STATUS: 200 BODY: {'file_name': 'cv_v2.pdf', 'uploaded_at': '2026-12-29T16:57:18.230011Z', 'expires_at': '2027-01-28T16:57:18.230011Z', 'skills_count': 4, 'retention_days': 30, 'message': None}
DB_AFTER_UPLOAD_2_RESUMES: {'n': 1, 'file_name': 'cv_v2.pdf', 'days': 30}
DB_AFTER_UPLOAD_2_SKILLS: ['aws', 'docker', 'git', 'sql']
CLEANUP_DELETED_ROWS: 1
DB_AFTER_CLEANUP_RESUMES_COUNT: 0
DB_AFTER_CLEANUP_SKILLS: ['aws', 'docker', 'git', 'sql']
GET_RESUME_AFTER_CLEANUP_STATUS: 404
GET_SKILLS_AFTER_CLEANUP: 200 {'skills': ['aws', 'docker', 'git', 'sql']}
DELETE_RESUME_STATUS: 200 BODY: {'message': 'Resume and extracted skills deleted. Upload a new resume to rebuild your profile.'}
DB_AFTER_DELETE_RESUMES_COUNT: 0 SKILLS_COUNT: 0
```

## 5. `localhost` Check

Command: `git grep -n "localhost" -- src/ scripts/ sql/ tests/ .github/` returned no matches (exit code `1`).
