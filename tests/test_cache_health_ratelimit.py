from datetime import datetime, timezone
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from redis.exceptions import RedisError

from src.api import cache
from src.api.auth import UserOut, get_current_user
from src.api.main import app, get_db, limiter

POSTED = datetime(2026, 12, 29, 10, 0, 0, tzinfo=timezone.utc)
USER_A = UserOut(id=1, email="a@example.com", created_at=POSTED)
USER_B = UserOut(id=2, email="b@example.com", created_at=POSTED)


class FakeRedis:
    def __init__(self):
        self.store: dict[str, str] = {}

    def get(self, key: str):
        return self.store.get(key)

    def setex(self, key: str, ttl: int, value: str):
        self.store[key] = value

    def incr(self, key: str) -> int:
        val = int(self.store.get(key, "0")) + 1
        self.store[key] = str(val)
        return val

    def ping(self) -> bool:
        return True


class BrokenRedis:
    def get(self, key: str):
        raise RedisError("connection lost")

    def setex(self, key: str, ttl: int, value: str):
        raise RedisError("connection lost")

    def incr(self, key: str) -> int:
        raise RedisError("connection lost")

    def ping(self) -> bool:
        raise RedisError("connection lost")


def setup_function():
    limiter._storage.reset()


def teardown_function():
    app.dependency_overrides.clear()
    limiter._storage.reset()


def test_search_caches_hit_miss_and_invalidates_on_version_bump(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(cache, "get_redis_client", lambda: fake)

    mock_conn = MagicMock()
    res = MagicMock()
    res.mappings.return_value.all.return_value = [
        {
            "job_id": 10,
            "title": "Data Analyst",
            "company": "Acme",
            "city": "Bengaluru",
            "url": "https://example.com/10",
            "posted_at": POSTED,
            "skills": ["sql"],
        }
    ]
    mock_conn.execute.return_value = res
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)

    client = TestClient(app)
    r1 = client.get("/search", params={"q": "sql", "limit": 5})
    assert r1.status_code == 200
    assert r1.headers.get("x-cache") == "MISS"
    assert mock_conn.execute.call_count == 1

    r2 = client.get("/search", params={"q": "sql", "limit": 5})
    assert r2.status_code == 200
    assert r2.headers.get("x-cache") == "HIT"
    assert r2.json() == r1.json()
    assert mock_conn.execute.call_count == 1

    # Simulate ingestion run clearing the cache via global version bump.
    assert cache.bump_cache_version() is True
    r3 = client.get("/search", params={"q": "sql", "limit": 5})
    assert r3.status_code == 200
    assert r3.headers.get("x-cache") == "MISS"
    assert mock_conn.execute.call_count == 2


def test_match_caches_per_user_and_invalidates_on_user_version_bump(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(cache, "get_redis_client", lambda: fake)

    def _make_conn():
        conn = MagicMock()
        r_skills = MagicMock()
        r_skills.fetchall.return_value = [("sql",)]
        r_resume = MagicMock()
        r_resume.mappings.return_value.first.return_value = None
        r_jobs = MagicMock()
        r_jobs.mappings.return_value.all.return_value = [
            {
                "job_id": 42,
                "title": "SQL Analyst",
                "company": "DataCo",
                "location": "Bengaluru",
                "category": "data_analytics",
                "job_type": "Full-time",
                "posted_at": POSTED,
                "description": "SQL queries and reporting",
                "url": "https://example.com/42",
                "skills": ["sql"],
            }
        ]
        conn.execute.side_effect = [r_skills, r_resume, r_jobs]
        return conn

    conn_a1 = _make_conn()
    app.dependency_overrides[get_db] = lambda: (yield conn_a1)
    app.dependency_overrides[get_current_user] = lambda: USER_A
    client = TestClient(app)

    ra1 = client.get("/match", params={"limit": 5})
    assert ra1.status_code == 200
    assert ra1.headers.get("x-cache") == "MISS"

    ra2 = client.get("/match", params={"limit": 5})
    assert ra2.status_code == 200
    assert ra2.headers.get("x-cache") == "HIT"

    # Different user gets its own cache key (MISS).
    conn_b1 = _make_conn()
    app.dependency_overrides[get_db] = lambda: (yield conn_b1)
    app.dependency_overrides[get_current_user] = lambda: USER_B
    rb1 = client.get("/match", params={"limit": 5})
    assert rb1.status_code == 200
    assert rb1.headers.get("x-cache") == "MISS"

    # Per-user bump clears USER_A only, keeping USER_B cached.
    cache.bump_user_cache_version(USER_A.id)
    app.dependency_overrides[get_current_user] = lambda: USER_B
    rb2 = client.get("/match", params={"limit": 5})
    assert rb2.headers.get("x-cache") == "HIT"

    conn_a2 = _make_conn()
    app.dependency_overrides[get_db] = lambda: (yield conn_a2)
    app.dependency_overrides[get_current_user] = lambda: USER_A
    ra3 = client.get("/match", params={"limit": 5})
    assert ra3.headers.get("x-cache") == "MISS"


def test_cache_disabled_or_error_falls_back_gracefully(monkeypatch):
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.all.return_value = []
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    client = TestClient(app)

    monkeypatch.setattr(cache, "get_redis_client", lambda: None)
    r_disabled = client.get("/search", params={"q": "sql"})
    assert r_disabled.status_code == 200
    assert r_disabled.headers.get("x-cache") == "BYPASS"

    monkeypatch.setattr(cache, "get_redis_client", lambda: BrokenRedis())
    r_error = client.get("/search", params={"q": "sql"})
    assert r_error.status_code == 200
    assert r_error.headers.get("x-cache") == "BYPASS"


def test_health_reports_db_and_cache_status(monkeypatch):
    mock_conn = MagicMock()
    mock_conn.execute.return_value.scalar.return_value = 1
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    client = TestClient(app)

    monkeypatch.setattr(cache, "get_redis_client", lambda: FakeRedis())
    h_ok = client.get("/health")
    assert h_ok.status_code == 200
    assert h_ok.json() == {"status": "ok", "database": "ok", "cache": "ok"}

    monkeypatch.setattr(cache, "get_redis_client", lambda: None)
    h_disabled = client.get("/health")
    assert h_disabled.status_code == 200
    assert h_disabled.json()["cache"] == "disabled"

    monkeypatch.setattr(cache, "get_redis_client", lambda: BrokenRedis())
    h_cache_err = client.get("/health")
    assert h_cache_err.status_code == 200
    assert h_cache_err.json()["cache"] == "error"

    mock_conn.execute.side_effect = RuntimeError("db down")
    h_db_err = client.get("/health")
    assert h_db_err.status_code == 503
    assert h_db_err.json()["database"] == "error"


def test_rate_limit_returns_429_after_threshold():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "total_postings": 10,
        "distinct_companies": 5,
        "earliest_posted_at": None,
        "latest_posted_at": None,
        "last_ingest_at": None,
    }
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    client = TestClient(app)

    statuses = [client.get("/stats").status_code for _ in range(61)]
    assert statuses[:60] == [200] * 60
    assert statuses[60] == 429


def test_cors_exposes_x_cache_and_retry_after():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "total_postings": 10,
        "distinct_companies": 5,
        "earliest_posted_at": None,
        "latest_posted_at": None,
        "last_ingest_at": None,
    }
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    resp = TestClient(app).get(
        "/stats",
        headers={"Origin": "http://127.0.0.1:3000"},
    )
    expose = (resp.headers.get("access-control-expose-headers") or "").lower()
    assert "x-cache" in expose
    assert "retry-after" in expose


def test_cache_hit_skips_db_connection_for_search_and_match(monkeypatch):
    from src.api import auth

    fake = FakeRedis()
    monkeypatch.setattr(cache, "get_redis_client", lambda: fake)
    monkeypatch.setattr(auth, "JWT_SECRET", "unit-test-only-secret-key-32-bytes-min")
    token = auth.create_access_token(user_id=1)

    db_calls = {"search": 0, "match": 0}

    def _counting_search_db():
        db_calls["search"] += 1
        conn = MagicMock()
        res = MagicMock()
        res.mappings.return_value.all.return_value = [
            {
                "job_id": 10,
                "title": "Data Analyst",
                "company": "Acme",
                "city": "Bengaluru",
                "url": "https://example.com/10",
                "posted_at": POSTED,
                "skills": ["sql"],
            }
        ]
        conn.execute.return_value = res
        yield conn

    client = TestClient(app)

    # /search: MISS opens DB once, HIT opens DB zero additional times.
    app.dependency_overrides[get_db] = _counting_search_db
    s1 = client.get("/search", params={"q": "sql", "limit": 5})
    assert s1.headers.get("x-cache") == "MISS"
    assert db_calls["search"] == 1

    s2 = client.get("/search", params={"q": "sql", "limit": 5})
    assert s2.headers.get("x-cache") == "HIT"
    assert db_calls["search"] == 1

    # /match (real Bearer JWT, NO get_current_user override): MISS opens DB once, HIT zero additional times.
    def _counting_match_db():
        db_calls["match"] += 1
        conn = MagicMock()
        r_user = MagicMock()
        r_user.mappings.return_value.first.return_value = {
            "id": 1,
            "email": "a@example.com",
            "created_at": POSTED,
        }
        r_skills = MagicMock()
        r_skills.fetchall.return_value = [("sql",)]
        r_resume = MagicMock()
        r_resume.mappings.return_value.first.return_value = None
        r_jobs = MagicMock()
        r_jobs.mappings.return_value.all.return_value = [
            {
                "job_id": 42,
                "title": "SQL Analyst",
                "company": "DataCo",
                "location": "Bengaluru",
                "category": "data_analytics",
                "job_type": "Full-time",
                "posted_at": POSTED,
                "description": "SQL queries",
                "url": "https://example.com/42",
                "skills": ["sql"],
            }
        ]
        conn.execute.side_effect = [r_user, r_skills, r_resume, r_jobs]
        yield conn

    app.dependency_overrides[get_db] = _counting_match_db
    headers = {"Authorization": f"Bearer {token}"}
    m1 = client.get("/match", params={"limit": 5}, headers=headers)
    assert m1.status_code == 200
    assert m1.headers.get("x-cache") == "MISS"
    assert db_calls["match"] == 1

    m2 = client.get("/match", params={"limit": 5}, headers=headers)
    assert m2.status_code == 200
    assert m2.headers.get("x-cache") == "HIT"
    assert db_calls["match"] == 1
