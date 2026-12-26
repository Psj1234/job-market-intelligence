# Test Report — Phase 2 (Skill Enrichment)

All outputs below are copied verbatim from commands executed during Stage 6 (Code and test run).

## 1. TDD Red (`tests/test_skills.py` before `src/transform/skills.py`)

Command: `.\.venv\Scripts\pytest.exe` (exit code `1`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collected 7 items / 1 error

=================================== ERRORS ====================================
____________________ ERROR collecting tests/test_skills.py ____________________
ImportError while importing test module 'D:\vs\projects\job-market-intelligence\tests\test_skills.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
C:\Users\SWAMI\AppData\Local\Programs\Python\Python314\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_skills.py:1: in <module>
    from src.transform import skills
E   ModuleNotFoundError: No module named 'src.transform'
=========================== short test summary info ===========================
ERROR tests/test_skills.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
============================== 1 error in 2.09s ===============================
```

## 2. TDD Green (`tests/test_skills.py` after `src/transform/skills.py`)

Command: `.\.venv\Scripts\pytest.exe -v` (exit code `0`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- D:\vs\projects\job-market-intelligence\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\vs\projects\job-market-intelligence
plugins: anyio-4.16.0
collecting ... collected 11 items

tests/test_config.py::test_database_url_is_non_empty_string PASSED       [  9%]
tests/test_jsearch.py::test_normalise_maps_all_fields PASSED             [ 18%]
tests/test_jsearch.py::test_normalise_falls_back_to_job_location_when_city_missing PASSED [ 27%]
tests/test_jsearch.py::test_fetch_page_raises_without_api_key PASSED     [ 36%]
tests/test_jsearch.py::test_fetch_page_retries_once_on_429_and_succeeds PASSED [ 45%]
tests/test_jsearch.py::test_fetch_page_raises_clear_error_after_5xx_without_leaking_key PASSED [ 54%]
tests/test_jsearch.py::test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id PASSED [ 63%]
tests/test_skills.py::test_skill_patterns_match_exact_24_skills PASSED   [ 72%]
tests/test_skills.py::test_extract_skills_handles_variants_and_case PASSED [ 81%]
tests/test_skills.py::test_extract_skills_respects_word_boundaries_and_capital_r PASSED [ 90%]
tests/test_skills.py::test_extract_job_skills_handles_none_and_tracks_title_only PASSED [100%]

============================= 11 passed in 0.57s ==============================
```

`git diff tests/test_config.py tests/test_jsearch.py` → *(empty — untouched).*

## 3. Running `src.transform.run_skills` twice (idempotency & coverage)

```text
---RUN 1---
Jobs scanned: 233
Skill pairs extracted: 811
Skill rows newly inserted: 811
Jobs with at least one skill: 184 / 233 (79.0%)
Skills found only in title: 1 / 811 (0.1%)
---RUN 2---
Jobs scanned: 233
Skill pairs extracted: 811
Skill rows newly inserted: 0
Jobs with at least one skill: 184 / 233 (79.0%)
Skills found only in title: 1 / 811 (0.1%)
```

## 4. Top 10 skills query (`psql`)

```text
      skill       | count 
------------------+-------
 sql              |   116
 python           |   110
 machine learning |    65
 power bi         |    49
 statistics       |    48
 excel            |    46
 azure            |    45
 etl              |    38
 tableau          |    36
 aws              |    35
(10 rows)

 total_job_skills 
------------------
              811
(1 row)
```

## 5. Spot-check on real matched snippets (false-positive check)

```text
=== r (showing 5) ===
  id=14: ... statistics. • Python or R for analysis is useful. ...
  id=80: ...ise in scripting Python, R.  AI / DL Frameworks  Kn...
  id=82: ... languages (e.g., Python/R, SQL, data visualization...
  id=90: ...Proficiency in Python or R for data analysis and mo...
  id=202: ...miliarity with Python or R for data analysis.  Expe...
=== git (showing 5) ===
  id=90: ...on control tools such as Git is an advantage.  Techni...
  id=145: ...ls, governance, lineage, Git-based development, autom...
  id=146: ...Hands-on experience with Git, code review, automated ...
  id=236: ...onment and familiar with git/Bitbucket processes • Dr...
  id=249: ...ntrol and CI/CD systems (Git). • Engineering for Scal...
=== data visualisation (showing 5) ===
  id=2: ...nagement, Data Cleaning, Data Visualization | Role Summary The Data ...
  id=13: ...ing Power BI • Implement data visualization best practices (KPI card...
  id=23: ...s in Excel, data mining, data visualization, and data creation/manag...
  id=82: ...es (e.g., Python/R, SQL, data visualization tools such as Tableau/Po...
  id=90: ...ulation. Experience with data visualization tools such as Tableau or...
```
All 24 skills matched real postings (ranging from `sql: 116` down to `a/b testing: 3`).
