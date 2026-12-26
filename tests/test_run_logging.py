from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock

import requests

import src.config
from src.app import dashboard
from src.ingest import jsearch, run_ingest
from src.transform import run_skills

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "sql" / "001_schema.sql"
WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "weekly_ingest.yml"


def test_config_normalise_database_url():
    assert (
        src.config.normalise_database_url("postgres://u:p@host:5432/db?sslmode=require")
        == "postgresql+psycopg2://u:p@host:5432/db?sslmode=require"
    )
    assert (
        src.config.normalise_database_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg2://u:p@host:5432/db"
    )
    ok = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"
    assert src.config.normalise_database_url(ok) == ok


def test_schema_defines_ingest_runs_with_required_columns():
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS ingest_runs" in sql
    for col in (
        "id",
        "started_at",
        "finished_at",
        "source",
        "query",
        "rows_fetched",
        "rows_upserted",
        "status",
        "error",
    ):
        assert col in sql


def test_log_ingest_run_records_success_and_failure():
    mock_conn = MagicMock()
    mock_engine = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_conn

    started = datetime(2026, 12, 26, 20, 0, tzinfo=timezone.utc)
    finished = datetime(2026, 12, 26, 20, 0, 5, tzinfo=timezone.utc)

    run_ingest.log_ingest_run(
        mock_engine,
        started_at=started,
        finished_at=finished,
        source="jsearch",
        query="data analyst jobs in India",
        rows_fetched=40,
        rows_upserted=39,
        status="success",
        error=None,
    )
    params = mock_conn.execute.call_args.args[1]
    assert params["source"] == "jsearch"
    assert params["query"] == "data analyst jobs in India"
    assert params["rows_fetched"] == 40
    assert params["rows_upserted"] == 39
    assert params["status"] == "success"
    assert params["error"] is None

    run_ingest.log_ingest_run(
        mock_engine,
        started_at=started,
        finished_at=finished,
        source="jsearch",
        query="data scientist jobs in India",
        rows_fetched=0,
        rows_upserted=0,
        status="failed",
        error="HTTP 503 after retry",
    )
    fail_params = mock_conn.execute.call_args.args[1]
    assert fail_params["status"] == "failed"
    assert fail_params["error"] == "HTTP 503 after retry"


def test_log_skills_run_records_skills_source():
    mock_conn = MagicMock()
    mock_engine = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_conn

    started = datetime(2026, 12, 26, 20, 1, tzinfo=timezone.utc)
    finished = datetime(2026, 12, 26, 20, 1, 3, tzinfo=timezone.utc)

    run_skills.log_skills_run(
        mock_engine,
        started_at=started,
        finished_at=finished,
        rows_fetched=233,
        rows_upserted=0,
        status="success",
        error=None,
    )
    params = mock_conn.execute.call_args.args[1]
    assert params["source"] == "skills"
    assert params["query"] == "all_jobs"
    assert params["rows_fetched"] == 233
    assert params["rows_upserted"] == 0
    assert params["status"] == "success"


def test_dashboard_format_last_run_handles_datetime_and_none():
    assert dashboard.format_last_run(None) == "No successful run logged yet."
    ts = datetime(2026, 12, 26, 20, 30, 0, tzinfo=timezone.utc)
    formatted = dashboard.format_last_run(ts)
    assert "2026-12-26" in formatted
    assert "20:30:00" in formatted
    assert "UTC" in formatted


def test_weekly_workflow_yaml_contains_schedule_secrets_and_steps():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert 'cron: "30 20 * * 0"' in text
    assert "workflow_dispatch" in text
    assert "secrets.DATABASE_URL" in text
    assert "secrets.RAPIDAPI_KEY" in text
    for step in (
        "scripts/setup_db.py",
        "src.ingest.run_ingest",
        "src.transform.run_skills",
        "scripts/run_views.py",
        "scripts/check_data.py",
    ):
        assert step in text


def test_fetch_page_retries_once_on_timeout_and_uses_60s_timeout(monkeypatch):
    monkeypatch.setattr(jsearch, "RAPIDAPI_KEY", "fake-key-for-test")
    resp_ok = MagicMock(status_code=200)
    resp_ok.json.return_value = {"status": "OK", "data": {"jobs": []}}
    mock_get = MagicMock(side_effect=[requests.Timeout("timed out"), resp_ok])
    mock_sleep = MagicMock()
    monkeypatch.setattr(jsearch.requests, "get", mock_get)
    monkeypatch.setattr(jsearch.time, "sleep", mock_sleep)

    jobs = jsearch.fetch_page("business analyst jobs in India", num_pages=5)

    assert jobs == []
    assert mock_get.call_count == 2
    assert mock_get.call_args.kwargs["timeout"] >= 60
    mock_sleep.assert_called_once_with(jsearch.RETRY_WAIT_SECONDS)
