from pathlib import Path
from unittest.mock import MagicMock

from scripts import check_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VIEWS_SQL_PATH = PROJECT_ROOT / "sql" / "002_views.sql"
CHECKS_SQL_PATH = PROJECT_ROOT / "sql" / "checks.sql"

EXPECTED_VIEWS = [
    "v_top_skills",
    "v_top_skills_by_city",
    "v_skill_trend_weekly",
    "v_postings_weekly",
    "v_salary_by_category",
    "v_company_hiring",
]

EXPECTED_CHECKS = [
    "no_null_skill",
    "no_orphan_job_skills",
    "no_negative_counts",
    "weekly_buckets_in_order",
]


def test_parse_checks_extracts_named_queries():
    sample_sql = """
    -- check: alpha
    SELECT 0;

    -- check: beta
    SELECT COUNT(*)
    FROM raw_jobs;
    """
    parsed = check_data.parse_checks(sample_sql)
    assert parsed == [
        ("alpha", "SELECT 0;"),
        ("beta", "SELECT COUNT(*)\n    FROM raw_jobs;"),
    ]


def test_run_checks_returns_zero_when_all_pass(capsys):
    mock_conn = MagicMock()
    mock_conn.execute.return_value.scalar.return_value = 0
    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_conn

    checks = [("c1", "SELECT 0;"), ("c2", "SELECT 0;")]
    exit_code = check_data.run_checks(mock_engine, checks)

    out = capsys.readouterr().out
    assert exit_code == 0
    assert "PASS c1" in out
    assert "PASS c2" in out


def test_run_checks_returns_nonzero_when_any_fails(capsys):
    mock_conn = MagicMock()
    mock_conn.execute.return_value.scalar.side_effect = [0, 3]
    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_conn

    checks = [("good_check", "SELECT 0;"), ("bad_check", "SELECT 3;")]
    exit_code = check_data.run_checks(mock_engine, checks)

    out = capsys.readouterr().out
    assert exit_code == 1
    assert "PASS good_check" in out
    assert "FAIL bad_check" in out
    assert "3" in out


def test_views_sql_defines_all_six_views_idempotently():
    sql_text = VIEWS_SQL_PATH.read_text(encoding="utf-8")
    for view_name in EXPECTED_VIEWS:
        assert f"CREATE OR REPLACE VIEW {view_name}" in sql_text


def test_checks_sql_contains_all_four_checks():
    sql_text = CHECKS_SQL_PATH.read_text(encoding="utf-8")
    names = [name for name, _ in check_data.parse_checks(sql_text)]
    assert names == EXPECTED_CHECKS
