from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import IntegrityError

from src.api import auth
from src.api.main import app, get_db

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MIGRATION_PATH = PROJECT_ROOT / "sql" / "004_users.sql"
TEST_SECRET = "unit-test-only-secret-key-32-bytes-min"
SAMPLE_CREATED_AT = datetime(2026, 12, 29, 12, 0, 0, tzinfo=timezone.utc)


def _override_db(mock_conn: MagicMock):
    def _dep():
        yield mock_conn

    app.dependency_overrides[get_db] = _dep


def _clear_overrides():
    app.dependency_overrides.clear()


def test_hash_and_verify_password():
    hashed = auth.hash_password("correct-horse-9")
    assert hashed != "correct-horse-9"
    assert hashed.startswith("$2")
    assert auth.verify_password("correct-horse-9", hashed) is True
    assert auth.verify_password("wrong-password-1", hashed) is False


def test_create_and_decode_access_token(monkeypatch):
    monkeypatch.setattr(auth, "JWT_SECRET", TEST_SECRET)
    token = auth.create_access_token(user_id=42)
    payload = auth.decode_access_token(token)
    assert payload["sub"] == "42"
    delta = timedelta(seconds=payload["exp"] - payload["iat"])
    assert delta == timedelta(hours=24)

    monkeypatch.setattr(auth, "JWT_SECRET", None)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        auth.create_access_token(user_id=42)


def test_signup_creates_user_and_normalises_email():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "id": 7,
        "email": "student@example.com",
        "created_at": SAMPLE_CREATED_AT,
    }
    _override_db(mock_conn)
    try:
        client = TestClient(app)
        resp = client.post(
            "/auth/signup",
            json={"email": "  Student@Example.COM ", "password": "strongpassword1"},
        )
    finally:
        _clear_overrides()

    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 7
    assert body["email"] == "student@example.com"
    assert "created_at" in body
    assert "password_hash" not in body
    assert "password" not in body

    insert_params = mock_conn.execute.call_args.args[1]
    assert insert_params["email"] == "student@example.com"
    assert insert_params["password_hash"] != "strongpassword1"
    mock_conn.commit.assert_called_once()


def test_signup_rejects_duplicate_short_password_and_bad_email():
    mock_conn = MagicMock()
    mock_conn.execute.side_effect = IntegrityError("dup", {}, Exception("unique"))
    _override_db(mock_conn)
    try:
        client = TestClient(app)
        dup_resp = client.post(
            "/auth/signup",
            json={"email": "student@example.com", "password": "strongpassword1"},
        )
        short_resp = client.post(
            "/auth/signup",
            json={"email": "new@example.com", "password": "short"},
        )
        bad_email_resp = client.post(
            "/auth/signup",
            json={"email": "not-an-email", "password": "strongpassword1"},
        )
    finally:
        _clear_overrides()

    assert dup_resp.status_code == 409
    mock_conn.rollback.assert_called_once()
    assert short_resp.status_code == 422
    assert bad_email_resp.status_code == 422


def test_login_returns_bearer_token_and_rejects_wrong_password(monkeypatch):
    monkeypatch.setattr(auth, "JWT_SECRET", TEST_SECRET)
    pw_hash = auth.hash_password("strongpassword1")
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.first.return_value = {
        "id": 7,
        "email": "student@example.com",
        "password_hash": pw_hash,
        "created_at": SAMPLE_CREATED_AT,
    }
    _override_db(mock_conn)
    try:
        client = TestClient(app)
        ok_resp = client.post(
            "/auth/login",
            json={"email": "STUDENT@example.com", "password": "strongpassword1"},
        )
        wrong_resp = client.post(
            "/auth/login",
            json={"email": "student@example.com", "password": "wrongpassword9"},
        )
        mock_conn.execute.return_value.mappings.return_value.first.return_value = None
        unknown_resp = client.post(
            "/auth/login",
            json={"email": "missing@example.com", "password": "strongpassword1"},
        )
    finally:
        _clear_overrides()

    assert ok_resp.status_code == 200
    body = ok_resp.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and len(body["access_token"]) > 10
    decoded = auth.decode_access_token(body["access_token"])
    assert decoded["sub"] == "7"

    assert wrong_resp.status_code == 401
    assert unknown_resp.status_code == 401


def test_auth_me_requires_valid_bearer_token(monkeypatch):
    monkeypatch.setattr(auth, "JWT_SECRET", TEST_SECRET)
    valid_token = auth.create_access_token(user_id=7)

    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.first.return_value = {
        "id": 7,
        "email": "student@example.com",
        "created_at": SAMPLE_CREATED_AT,
    }
    _override_db(mock_conn)
    try:
        client = TestClient(app)
        ok_resp = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {valid_token}"},
        )
        missing_resp = client.get("/auth/me")
        invalid_resp = client.get(
            "/auth/me",
            headers={"Authorization": "Bearer not-a-real-jwt"},
        )
        bad_sig_token = valid_token[:-4] + ("AAAA" if not valid_token.endswith("AAAA") else "BBBB")
        bad_sig_resp = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {bad_sig_token}"},
        )

        # Build an already-expired token directly using PyJWT.
        import jwt

        expired_token = jwt.encode(
            {
                "sub": "7",
                "iat": int((datetime.now(timezone.utc) - timedelta(hours=25)).timestamp()),
                "exp": int((datetime.now(timezone.utc) - timedelta(hours=1)).timestamp()),
            },
            TEST_SECRET,
            algorithm="HS256",
        )
        expired_resp = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
    finally:
        _clear_overrides()

    assert ok_resp.status_code == 200
    assert ok_resp.json() == {
        "id": 7,
        "email": "student@example.com",
        "created_at": SAMPLE_CREATED_AT.isoformat().replace("+00:00", "Z"),
    }
    assert missing_resp.status_code == 401
    assert invalid_resp.status_code == 401
    assert bad_sig_resp.status_code == 401
    assert expired_resp.status_code == 401


def test_public_endpoints_remain_accessible_without_auth():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.all.return_value = []
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "total_postings": 0,
        "distinct_companies": 0,
        "earliest_posted_at": None,
        "latest_posted_at": None,
        "last_ingest_at": None,
    }
    _override_db(mock_conn)
    try:
        client = TestClient(app)
        assert client.get("/search?q=sql").status_code == 200
        assert client.get("/skills").status_code == 200
        assert client.get("/stats").status_code == 200
    finally:
        _clear_overrides()


def test_users_migration_sql_is_idempotent():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS users" in sql
    for col in ("id", "email", "password_hash", "created_at"):
        assert col in sql
    assert "UNIQUE" in sql
