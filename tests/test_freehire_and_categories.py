from pathlib import Path
from unittest.mock import MagicMock

from src.ingest import categories, dedupe, freehire
from src.transform import skills

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MIGRATION_PATH = PROJECT_ROOT / "sql" / "003_v2_categories.sql"
WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "weekly_ingest.yml"

REQUIRED_CATEGORIES = {
    "data_analytics",
    "software_engineering",
    "marketing",
    "sales",
    "finance",
    "hr",
    "design",
    "operations",
}

FAKE_FREEHIRE_JOB = {
    "public_slug": "data-analyst-homelane-cwvvqsy6",
    "title": "Data Analyst",
    "company": "HomeLane",
    "location": "Bengaluru, Karnataka, India",
    "cities": ["Bengaluru"],
    "description": "<p>Write <strong>SQL</strong> &amp; Python.</p><ul><li>Power BI</li></ul>",
    "category": "data_analytics",
    "posted_at": "2026-12-28T16:45:16Z",
    "apply_url": "https://freehire.me/api/v1/go/data-analyst-homelane-cwvvqsy6?src=web",
    "url": "",
    "skills": ["powerbi", "data-analytics", "data-visualization", "sklearn", "a-b-testing", "google-sheets", "SQL"],
}


def test_categories_map_and_weekly_rotation():
    assert REQUIRED_CATEGORIES.issubset(set(categories.CATEGORIES.keys()))
    assert categories.CATEGORIES["data_analytics"] == [
        "data analyst",
        "data scientist",
        "business analyst",
        "analytics engineer",
    ]
    seen = set()
    for week in range(1, 5):
        subset = categories.get_weekly_jsearch_categories(week)
        assert len(subset) == 2
        seen.update(subset)
    assert REQUIRED_CATEGORIES.issubset(seen)


def test_normalise_skill_handles_aliases_and_slugs():
    assert skills.normalise_skill("powerbi") == "power bi"
    assert skills.normalise_skill("power-bi") == "power bi"
    assert skills.normalise_skill("data-analytics") == "data analytics"
    assert skills.normalise_skill("data-visualization") == "data visualisation"
    assert skills.normalise_skill("sklearn") == "scikit-learn"
    assert skills.normalise_skill("a-b-testing") == "a/b testing"
    assert skills.normalise_skill("google-sheets") == "google sheets"
    assert skills.normalise_skill("SQL") == "sql"
    assert skills.normalise_skill("  ") is None


def test_normalise_freehire_maps_fields_strips_html_and_normalises_skills():
    row, norm_skills = freehire.normalise_freehire(FAKE_FREEHIRE_JOB, fallback_category="data_analytics")
    assert row["source"] == "freehire"
    assert row["source_job_id"] == "data-analyst-homelane-cwvvqsy6"
    assert row["title"] == "Data Analyst"
    assert row["company"] == "HomeLane"
    assert row["location"] == "Bengaluru"
    assert row["category"] == "data_analytics"
    assert row["job_type"] is None
    assert row["posted_at"] == "2026-12-28T16:45:16Z"
    assert row["url"] == "https://freehire.me/api/v1/go/data-analyst-homelane-cwvvqsy6?src=web"
    assert "<p>" not in row["description"]
    assert "SQL & Python" in row["description"]
    assert set(norm_skills) == {
        "power bi",
        "data analytics",
        "data visualisation",
        "scikit-learn",
        "a/b testing",
        "google sheets",
        "sql",
    }


def test_fetch_freehire_jobs_pages_until_limit(monkeypatch):
    page1 = MagicMock(status_code=200)
    page1.json.return_value = {
        "data": [{"public_slug": f"job-{i}"} for i in range(100)],
        "meta": {"total": 150, "limit": 100, "offset": 0},
    }
    page2 = MagicMock(status_code=200)
    page2.json.return_value = {
        "data": [{"public_slug": f"job-{i}"} for i in range(100, 150)],
        "meta": {"total": 150, "limit": 100, "offset": 100},
    }
    mock_get = MagicMock(side_effect=[page1, page2])
    monkeypatch.setattr(freehire.requests, "get", mock_get)

    jobs = freehire.fetch_freehire_jobs("data analyst", limit=120)

    assert len(jobs) == 120
    assert mock_get.call_count == 2
    assert mock_get.call_args_list[0].kwargs["params"]["offset"] == 0
    assert mock_get.call_args_list[1].kwargs["params"]["offset"] == 100


def test_dedupe_keys_normalise_urls_and_tcl():
    assert (
        dedupe.dedupe_key_url("https://Example.com/jobs/42/?utm=1#top")
        == "https://example.com/jobs/42"
    )
    assert (
        dedupe.dedupe_key_url("https://freehire.me/api/v1/go/abc?src=web")
        is None
    )
    assert dedupe.dedupe_key_url("") is None

    k1 = dedupe.dedupe_key_tcl("Data  Analyst - BI", "Acme, Inc.", "Bengaluru")
    k2 = dedupe.dedupe_key_tcl("data analyst bi", "acme inc", "bengaluru")
    assert k1 == k2


def test_migration_sql_adds_job_type_and_guards_backfill():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")
    assert "ADD COLUMN IF NOT EXISTS job_type TEXT" in sql
    assert "WHERE job_type IS NULL" in sql
    assert "'data_analytics'" in sql


def test_workflow_runs_migration_freehire_and_rotated_jsearch():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert "scripts/migrate_v2.py" in text
    assert "src.ingest.freehire" in text
    assert "--rotate-weekly" in text
