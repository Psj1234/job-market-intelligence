from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from src.api.main import app, get_db


def _override_db():
    conn = MagicMock()
    conn.execute.return_value.mappings.return_value.one.return_value = {
        "total_postings": 10,
        "distinct_companies": 5,
        "earliest_posted_at": None,
        "latest_posted_at": None,
        "last_ingest_at": None,
    }
    app.dependency_overrides[get_db] = lambda: (yield conn)


def test_cors_allows_local_and_vercel_origins_and_blocks_unknown():
    _override_db()
    try:
        client = TestClient(app)

        local_preflight = client.options(
            "/match",
            headers={
                "Origin": "http://127.0.0.1:3000",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "Authorization",
            },
        )
        assert local_preflight.status_code == 200
        assert local_preflight.headers.get("access-control-allow-origin") == "http://127.0.0.1:3000"

        vercel_get = client.get(
            "/stats",
            headers={"Origin": "https://my-job-app.vercel.app"},
        )
        assert vercel_get.status_code == 200
        assert vercel_get.headers.get("access-control-allow-origin") == "https://my-job-app.vercel.app"

        evil_get = client.get(
            "/stats",
            headers={"Origin": "https://evil.example.com"},
        )
        assert evil_get.headers.get("access-control-allow-origin") is None
    finally:
        app.dependency_overrides.clear()
