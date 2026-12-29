from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
import pytest

from scripts import cleanup_resumes
from src.api import auth, resume
from src.api.auth import UserOut, get_current_user
from src.api.main import app, get_db

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MIGRATION_PATH = PROJECT_ROOT / "sql" / "005_resumes.sql"
WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "cleanup_resumes.yml"

FAKE_USER = UserOut(
    id=7,
    email="student@example.com",
    created_at=datetime(2026, 12, 29, 12, 0, 0, tzinfo=timezone.utc),
)
UPLOADED_AT = datetime(2026, 12, 29, 16, 0, 0, tzinfo=timezone.utc)
EXPIRES_10 = UPLOADED_AT + timedelta(days=10)
EXPIRES_30 = UPLOADED_AT + timedelta(days=30)


def make_minimal_pdf(text: str = "") -> bytes:
    """Build a tiny, valid single-page PDF with optional Helvetica text."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    content = (
        f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET\n" if text else ""
    ).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
        ),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(content)} >>\nstream\n".encode("ascii")
            + content
            + b"endstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return bytes(pdf)


def _override(mock_conn: MagicMock, user: UserOut | None = FAKE_USER):
    def _db():
        yield mock_conn

    app.dependency_overrides[get_db] = _db
    if user is not None:
        app.dependency_overrides[get_current_user] = lambda: user


def _clear():
    app.dependency_overrides.clear()


def test_extract_pdf_text_and_rejects_corrupt_bytes():
    pdf_bytes = make_minimal_pdf("Skills: SQL, Python, Power BI, and R")
    text = resume.extract_pdf_text(pdf_bytes)
    assert "SQL" in text
    assert "Python" in text

    with pytest.raises(ValueError, match="PDF"):
        resume.extract_pdf_text(b"%PDF-1.4 corrupt-body")


def test_upload_resume_parses_skills_and_sets_10_day_default():
    pdf_bytes = make_minimal_pdf("Experience with SQL, Python, Power BI and Docker")
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "file_name": "cv.pdf",
        "uploaded_at": UPLOADED_AT,
        "expires_at": EXPIRES_10,
    }
    _override(mock_conn)
    try:
        client = TestClient(app)
        resp = client.post(
            "/profile/resume",
            files={"file": ("cv.pdf", pdf_bytes, "application/pdf")},
        )
    finally:
        _clear()

    assert resp.status_code == 200
    body = resp.json()
    assert body["file_name"] == "cv.pdf"
    assert body["skills_count"] == 4
    assert body["retention_days"] == 10
    assert body["message"] is None
    assert "file_bytes" not in body

    first_params = mock_conn.execute.call_args_list[0].args[1]
    assert first_params["user_id"] == 7
    assert first_params["retention_days"] == 10
    mock_conn.commit.assert_called_once()


def test_upload_resume_accepts_30_days_and_blank_text_message():
    blank_pdf = make_minimal_pdf("")
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.one.return_value = {
        "file_name": "scan.pdf",
        "uploaded_at": UPLOADED_AT,
        "expires_at": EXPIRES_30,
    }
    _override(mock_conn)
    try:
        client = TestClient(app)
        resp = client.post(
            "/profile/resume",
            files={"file": ("scan.pdf", blank_pdf, "application/pdf")},
            data={"retention_days": "30"},
        )
    finally:
        _clear()

    assert resp.status_code == 200
    body = resp.json()
    assert body["skills_count"] == 0
    assert body["retention_days"] == 30
    assert body["message"] and "no text" in body["message"].lower()


def test_upload_resume_rejects_non_pdf_large_file_bad_retention_and_no_auth():
    valid_pdf = make_minimal_pdf("SQL")
    mock_conn = MagicMock()

    # Unauthenticated -> 401
    _override(mock_conn, user=None)
    try:
        client = TestClient(app)
        no_auth = client.post(
            "/profile/resume",
            files={"file": ("cv.pdf", valid_pdf, "application/pdf")},
        )
    finally:
        _clear()
    assert no_auth.status_code == 401

    _override(mock_conn)
    try:
        client = TestClient(app)
        wrong_ext = client.post(
            "/profile/resume",
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        fake_pdf = client.post(
            "/profile/resume",
            files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
        )
        corrupt_pdf = client.post(
            "/profile/resume",
            files={"file": ("bad.pdf", b"%PDF-1.4 broken", "application/pdf")},
        )
        too_big = client.post(
            "/profile/resume",
            files={
                "file": (
                    "big.pdf",
                    b"%PDF-1.4" + b"0" * (resume.MAX_RESUME_BYTES + 1),
                    "application/pdf",
                )
            },
        )
        bad_retention = client.post(
            "/profile/resume",
            files={"file": ("cv.pdf", valid_pdf, "application/pdf")},
            data={"retention_days": "15"},
        )
    finally:
        _clear()

    assert wrong_ext.status_code == 400
    assert fake_pdf.status_code == 400
    assert corrupt_pdf.status_code == 400
    assert too_big.status_code == 413
    assert bad_retention.status_code == 422


def test_get_resume_metadata_never_returns_bytes_and_404_when_missing():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.mappings.return_value.first.return_value = {
        "file_name": "cv.pdf",
        "uploaded_at": UPLOADED_AT,
        "expires_at": EXPIRES_10,
        "skills_count": 3,
    }
    _override(mock_conn)
    try:
        client = TestClient(app)
        ok_resp = client.get("/profile/resume")
        mock_conn.execute.return_value.mappings.return_value.first.return_value = None
        missing_resp = client.get("/profile/resume")
    finally:
        _clear()

    assert ok_resp.status_code == 200
    data = ok_resp.json()
    assert data["file_name"] == "cv.pdf"
    assert data["skills_count"] == 3
    assert "file_bytes" not in data
    assert missing_resp.status_code == 404

    _override(mock_conn, user=None)
    try:
        assert TestClient(app).get("/profile/resume").status_code == 401
    finally:
        _clear()


def test_delete_resume_removes_resume_and_skills():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.rowcount = 1
    _override(mock_conn)
    try:
        client = TestClient(app)
        resp = client.delete("/profile/resume")
    finally:
        _clear()

    assert resp.status_code == 200
    msg = resp.json()["message"].lower()
    assert "new resume" in msg
    executed_sql = " ".join(str(c.args[0]) for c in mock_conn.execute.call_args_list)
    assert "DELETE FROM resumes" in executed_sql
    assert "DELETE FROM user_skills" in executed_sql
    mock_conn.commit.assert_called_once()


def test_get_profile_skills_works_without_resume_row():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.fetchall.return_value = [
        ("docker",),
        ("python",),
        ("sql",),
    ]
    _override(mock_conn)
    try:
        client = TestClient(app)
        resp = client.get("/profile/skills")
    finally:
        _clear()

    assert resp.status_code == 200
    assert resp.json() == {"skills": ["docker", "python", "sql"]}

    _override(mock_conn, user=None)
    try:
        assert TestClient(app).get("/profile/skills").status_code == 401
    finally:
        _clear()


def test_cleanup_resumes_deletes_only_expired_resumes():
    mock_conn = MagicMock()
    mock_conn.execute.return_value.rowcount = 2
    mock_engine = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_conn

    deleted = cleanup_resumes.cleanup_expired_resumes(mock_engine)

    assert deleted == 2
    sql_text = str(mock_conn.execute.call_args.args[0])
    assert "DELETE FROM resumes" in sql_text
    assert "expires_at < NOW()" in sql_text
    assert "user_skills" not in sql_text


def test_resumes_migration_and_workflow_files():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS resumes" in sql
    assert "CREATE TABLE IF NOT EXISTS user_skills" in sql
    assert "BYTEA" in sql
    assert "ON DELETE CASCADE" in sql
    assert "UNIQUE" in sql

    wf = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert 'cron: "30 21 * * *"' in wf
    assert "workflow_dispatch" in wf
    assert "secrets.DATABASE_URL" in wf
    assert "scripts/cleanup_resumes.py" in wf
