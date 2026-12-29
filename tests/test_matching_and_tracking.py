from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from scripts import evaluate_matching
from src.api import matching
from src.api.auth import UserOut, get_current_user, get_optional_current_user
from src.api.main import app, get_db

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MIGRATION_PATH = PROJECT_ROOT / "sql" / "006_apply_clicks.sql"
EVAL_DATA_PATH = PROJECT_ROOT / "tests" / "eval_resume_jobs.json"

FAKE_USER = UserOut(
    id=7,
    email="student@example.com",
    created_at=datetime(2026, 12, 29, 12, 0, 0, tzinfo=timezone.utc),
)
POSTED = datetime(2026, 12, 28, 9, 0, 0, tzinfo=timezone.utc)


def _clear():
    app.dependency_overrides.clear()


def test_score_job_match_full_partial_and_zero_skills():
    user_skills = {"sql", "python", "power bi"}
    resume_text = "data analyst experienced in sql python power bi dashboards reporting"

    full = matching.score_job_match(
        user_skills=user_skills,
        job_skills={"sql", "python"},
        text_similarity=0.8,
    )
    assert full["matched_skills"] == ["python", "sql"]
    assert full["missing_skills"] == []
    assert full["match_pct"] == 94.0  # (0.7*1.0 + 0.3*0.8) * 100

    partial = matching.score_job_match(
        user_skills=user_skills,
        job_skills={"sql", "aws", "spark", "airflow"},
        text_similarity=0.2,
    )
    assert partial["matched_skills"] == ["sql"]
    assert partial["missing_skills"] == ["airflow", "aws", "spark"]
    assert partial["match_pct"] == 23.5  # (0.7*0.25 + 0.3*0.2) * 100

    no_skills_job = matching.score_job_match(
        user_skills=user_skills,
        job_skills=set(),
        text_similarity=0.62,
    )
    assert no_skills_job["matched_skills"] == []
    assert no_skills_job["missing_skills"] == []
    assert no_skills_job["match_pct"] == 62.0

    sims = matching.compute_tfidf_similarities(
        resume_text,
        [
            "Data analyst role building SQL and Power BI dashboards",
            "Truck driver logistics warehouse delivery schedule",
        ],
    )
    assert sims[0] > sims[1]
    assert 0.0 <= sims[1] <= sims[0] <= 1.0


def test_rank_jobs_orders_descending_and_breaks_ties_with_text():
    ranked = matching.rank_jobs(
        user_skills={"sql", "python"},
        resume_text="sql python business intelligence dashboards analytics",
        jobs=[
            {
                "job_id": 1,
                "title": "Warehouse Supervisor",
                "company": "LogiCo",
                "location": "Pune",
                "category": "operations",
                "job_type": "Full-time",
                "posted_at": POSTED,
                "description": "Manage warehouse inventory shifts and shipping",
                "url": "https://example.com/1",
                "skills": ["sql", "python"],
            },
            {
                "job_id": 2,
                "title": "Data Analyst",
                "company": "DataCo",
                "location": "Bengaluru",
                "category": "data_analytics",
                "job_type": "Full-time",
                "posted_at": POSTED,
                "description": "SQL Python analytics dashboards business intelligence",
                "url": "https://example.com/2",
                "skills": ["sql", "python"],
            },
        ],
        limit=10,
    )
    assert [r["job_id"] for r in ranked] == [2, 1]
    assert ranked[0]["match_pct"] > ranked[1]["match_pct"]
    assert ranked[0]["apply_url"] == "/go/2"


def test_match_endpoint_returns_ranked_jobs_and_requires_auth():
    mock_conn = MagicMock()
    r_skills = MagicMock()
    r_skills.fetchall.return_value = [("power bi",), ("python",), ("sql",)]
    r_resume = MagicMock()
    r_resume.mappings.return_value.first.return_value = None  # Falls back to joined user_skills
    r_jobs = MagicMock()
    r_jobs.mappings.return_value.all.return_value = [
        {
            "job_id": 10,
            "title": "Marketing Manager",
            "company": "BrandCo",
            "location": "Mumbai",
            "category": "marketing",
            "job_type": "Full-time",
            "posted_at": POSTED,
            "description": "Brand campaigns social media SEO",
            "url": "https://example.com/10",
            "skills": ["excel"],
        },
        {
            "job_id": 20,
            "title": "BI Data Analyst",
            "company": "InsightCo",
            "location": "Bengaluru",
            "category": "data_analytics",
            "job_type": "Full-time",
            "posted_at": POSTED,
            "description": "SQL Python Power BI dashboards Tableau",
            "url": "https://example.com/20",
            "skills": ["sql", "python", "power bi", "tableau"],
        },
    ]
    mock_conn.execute.side_effect = [r_skills, r_resume, r_jobs]

    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    app.dependency_overrides[get_current_user] = lambda: FAKE_USER
    try:
        resp = TestClient(app).get(
            "/match",
            params={"category": "data_analytics", "location": "Bengaluru", "job_type": "Full", "limit": 5},
        )
    finally:
        _clear()

    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 2
    assert body[0]["job_id"] == 20
    assert body[0]["matched_skills"] == ["power bi", "python", "sql"]
    assert body[0]["missing_skills"] == ["tableau"]
    assert body[0]["apply_url"] == "/go/20"
    assert body[0]["match_pct"] > body[1]["match_pct"]

    jobs_params = mock_conn.execute.call_args_list[2].args[1]
    assert jobs_params["category"] == "data_analytics"
    assert jobs_params["location"] == "%Bengaluru%"
    assert jobs_params["job_type"] == "%Full%"

    # Missing auth -> 401
    app.dependency_overrides[get_db] = lambda: (yield MagicMock())
    try:
        assert TestClient(app).get("/match").status_code == 401
    finally:
        _clear()


def test_job_detail_and_extended_search_filters():
    mock_conn = MagicMock()
    r_found = MagicMock()
    r_found.mappings.return_value.first.return_value = {
        "job_id": 20,
        "title": "Data Analyst",
        "company": "Acme",
        "location": "Bengaluru",
        "description": "SQL role",
        "salary_min": 800000,
        "salary_max": 1200000,
        "category": "data_analytics",
        "job_type": "Full-time",
        "posted_at": POSTED,
        "url": "https://example.com/20",
        "skills": ["sql"],
    }
    r_missing = MagicMock()
    r_missing.mappings.return_value.first.return_value = None
    r_search = MagicMock()
    r_search.mappings.return_value.all.return_value = []
    mock_conn.execute.side_effect = [r_found, r_missing, r_search]

    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    try:
        client = TestClient(app)
        ok = client.get("/jobs/20")
        miss = client.get("/jobs/99999")
        search = client.get(
            "/search",
            params={
                "q": "sql",
                "category": "data_analytics",
                "location": "Hyderabad",
                "job_type": "Internship",
            },
        )
    finally:
        _clear()

    assert ok.status_code == 200
    assert ok.json()["job_id"] == 20
    assert ok.json()["skills"] == ["sql"]
    assert miss.status_code == 404
    assert search.status_code == 200
    search_params = mock_conn.execute.call_args_list[2].args[1]
    assert search_params["category"] == "data_analytics"
    assert search_params["location"] == "%Hyderabad%"
    assert search_params["job_type"] == "%Internship%"


def test_go_logs_click_and_redirects_302_safely():
    mock_conn = MagicMock()
    r_job = MagicMock()
    r_job.mappings.return_value.first.return_value = {
        "id": 20,
        "url": "https://jobs.example.com/apply/20",
    }
    r_insert = MagicMock()
    mock_conn.execute.side_effect = [r_job, r_insert]

    # Anonymous click -> user_id None
    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    app.dependency_overrides[get_optional_current_user] = lambda: None
    try:
        resp_anon = TestClient(app).get("/go/20", follow_redirects=False)
    finally:
        _clear()

    assert resp_anon.status_code == 302
    assert resp_anon.headers["location"] == "https://jobs.example.com/apply/20"
    insert_params = mock_conn.execute.call_args_list[1].args[1]
    assert insert_params["job_id"] == 20
    assert insert_params["user_id"] is None
    mock_conn.commit.assert_called_once()

    # Authenticated click -> records user_id
    mock_conn2 = MagicMock()
    r_job2 = MagicMock()
    r_job2.mappings.return_value.first.return_value = {
        "id": 20,
        "url": "https://jobs.example.com/apply/20",
    }
    mock_conn2.execute.side_effect = [r_job2, MagicMock()]
    app.dependency_overrides[get_db] = lambda: (yield mock_conn2)
    app.dependency_overrides[get_optional_current_user] = lambda: FAKE_USER
    try:
        resp_auth = TestClient(app).get("/go/20", follow_redirects=False)
    finally:
        _clear()

    assert resp_auth.status_code == 302
    assert mock_conn2.execute.call_args_list[1].args[1]["user_id"] == 7

    # Missing or unsafe URL -> 404
    mock_conn3 = MagicMock()
    r_unsafe = MagicMock()
    r_unsafe.mappings.return_value.first.return_value = {
        "id": 21,
        "url": "javascript:alert(1)",
    }
    r_none = MagicMock()
    r_none.mappings.return_value.first.return_value = None
    mock_conn3.execute.side_effect = [r_unsafe, r_none]
    app.dependency_overrides[get_db] = lambda: (yield mock_conn3)
    app.dependency_overrides[get_optional_current_user] = lambda: None
    try:
        assert TestClient(app).get("/go/21", follow_redirects=False).status_code == 404
        assert TestClient(app).get("/go/99", follow_redirects=False).status_code == 404
    finally:
        _clear()


def test_analytics_applies_returns_aggregates_without_pii():
    mock_conn = MagicMock()
    r_top = MagicMock()
    r_top.mappings.return_value.all.return_value = [
        {"job_id": 20, "title": "Data Analyst", "company": "Acme", "category": "data_analytics", "clicks": 5}
    ]
    r_cat = MagicMock()
    r_cat.mappings.return_value.all.return_value = [
        {"category": "data_analytics", "clicks": 7}
    ]
    r_day = MagicMock()
    r_day.mappings.return_value.all.return_value = [
        {"day": "2026-12-29", "clicks": 7}
    ]
    mock_conn.execute.side_effect = [r_top, r_cat, r_day]

    app.dependency_overrides[get_db] = lambda: (yield mock_conn)
    try:
        resp = TestClient(app).get("/analytics/applies")
    finally:
        _clear()

    assert resp.status_code == 200
    body = resp.json()
    assert body["most_applied_jobs"][0]["clicks"] == 5
    assert body["applies_per_category"][0]["category"] == "data_analytics"
    assert body["applies_per_day"][0]["day"] == "2026-12-29"
    assert "email" not in str(body)
    assert "user_id" not in str(body)


def test_apply_clicks_migration_and_offline_evaluation():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS apply_clicks" in sql
    for col in ("id", "job_id", "user_id", "clicked_at"):
        assert col in sql
    assert "ON DELETE SET NULL" in sql
    assert "ON DELETE CASCADE" in sql

    result = evaluate_matching.evaluate_dataset(EVAL_DATA_PATH, k=10)
    assert result["total_jobs"] == 20
    assert result["k"] == 10
    assert 0.0 <= result["precision_at_k"] <= 1.0
    assert result["precision_at_k"] >= 0.7
