from datetime import datetime, timezone
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from src.api.main import app, get_db, normalise_database_url


def _make_fake_conn(execute_side_effect):
    conn = MagicMock()
    conn.execute.side_effect = execute_side_effect
    return conn


def _override_db(conn):
    def _dep():
        yield conn

    app.dependency_overrides[get_db] = _dep


def teardown_function():
    app.dependency_overrides.clear()


def test_normalise_database_url_rewrites_postgres_schemes():
    assert (
        normalise_database_url("postgres://u:p@host:5432/db?sslmode=require")
        == "postgresql+psycopg2://u:p@host:5432/db?sslmode=require"
    )
    assert (
        normalise_database_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg2://u:p@host:5432/db"
    )
    ok = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"
    assert normalise_database_url(ok) == ok


def test_search_returns_jobs_with_sorted_skills():
    posted = datetime(2026, 12, 20, 10, 0, tzinfo=timezone.utc)
    job_rows = [
        {
            "job_id": 42,
            "title": "Power BI Analyst",
            "company": "Acme Corp",
            "city": "Bengaluru",
            "url": "https://example.com/jobs/42",
            "posted_at": posted,
            "skills": ["sql", "power bi", "excel"],
        }
    ]
    res = MagicMock()
    res.mappings.return_value.all.return_value = job_rows
    conn = _make_fake_conn([res])
    _override_db(conn)

    client = TestClient(app)
    resp = client.get("/search", params={"q": "power bi"})

    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 1
    assert body[0]["job_id"] == 42
    assert body[0]["title"] == "Power BI Analyst"
    assert body[0]["company"] == "Acme Corp"
    assert body[0]["city"] == "Bengaluru"
    assert body[0]["skills"] == ["excel", "power bi", "sql"]


def test_search_passes_city_and_limit_parameters():
    res = MagicMock()
    res.mappings.return_value.all.return_value = []
    conn = _make_fake_conn([res])
    _override_db(conn)

    client = TestClient(app)
    resp = client.get("/search", params={"q": "sql", "city": "Bengaluru", "limit": 5})

    assert resp.status_code == 200
    assert resp.json() == []
    bound_params = conn.execute.call_args.args[1]
    assert bound_params["q"] == "%sql%"
    assert bound_params["city"] == "%Bengaluru%"
    assert bound_params["limit"] == 5


def test_search_returns_422_for_missing_or_empty_q():
    _override_db(MagicMock())
    client = TestClient(app)
    assert client.get("/search").status_code == 422
    assert client.get("/search", params={"q": ""}).status_code == 422


def test_search_returns_422_for_invalid_limit():
    _override_db(MagicMock())
    client = TestClient(app)
    assert client.get("/search", params={"q": "sql", "limit": 101}).status_code == 422
    assert client.get("/search", params={"q": "sql", "limit": 0}).status_code == 422


def test_skills_with_and_without_city():
    res_city = MagicMock()
    res_city.mappings.return_value.all.return_value = [
        {"skill": "sql", "postings": 22},
        {"skill": "python", "postings": 18},
    ]
    res_all = MagicMock()
    res_all.mappings.return_value.all.return_value = [
        {"skill": "sql", "postings": 116},
        {"skill": "python", "postings": 110},
    ]
    conn = _make_fake_conn([res_city, res_all])
    _override_db(conn)

    client = TestClient(app)
    r1 = client.get("/skills", params={"city": "Bengaluru"})
    assert r1.status_code == 200
    assert r1.json() == [
        {"skill": "sql", "postings": 22},
        {"skill": "python", "postings": 18},
    ]
    assert conn.execute.call_args_list[0].args[1]["city"] == "Bengaluru"

    r2 = client.get("/skills")
    assert r2.status_code == 200
    assert r2.json()[0] == {"skill": "sql", "postings": 116}


def test_stats_returns_market_summary():
    earliest = datetime(2012, 7, 27, 6, 3, 35, tzinfo=timezone.utc)
    latest = datetime(2026, 12, 25, 8, 0, tzinfo=timezone.utc)
    last_ingest = datetime(2026, 12, 25, 19, 17, 0, tzinfo=timezone.utc)

    res = MagicMock()
    res.mappings.return_value.one.return_value = {
        "total_postings": 233,
        "distinct_companies": 215,
        "earliest_posted_at": earliest,
        "latest_posted_at": latest,
        "last_ingest_at": last_ingest,
    }
    conn = _make_fake_conn([res])
    _override_db(conn)

    client = TestClient(app)
    resp = client.get("/stats")

    assert resp.status_code == 200
    assert resp.json() == {
        "total_postings": 233,
        "distinct_companies": 215,
        "earliest_posted_at": "2012-07-27T06:03:35Z",
        "latest_posted_at": "2026-12-25T08:00:00Z",
        "last_ingest_at": "2026-12-25T19:17:00Z",
    }
