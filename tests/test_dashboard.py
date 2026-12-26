import pandas as pd

from src.app import dashboard


def test_normalise_database_url_rewrites_postgres_schemes():
    assert (
        dashboard.normalise_database_url("postgres://u:p@host:5432/db?sslmode=require")
        == "postgresql+psycopg2://u:p@host:5432/db?sslmode=require"
    )
    assert (
        dashboard.normalise_database_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg2://u:p@host:5432/db"
    )
    already_ok = "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/jobmarket"
    assert dashboard.normalise_database_url(already_ok) == already_ok


def test_compute_kpis_from_views_and_empty_frames():
    top_skills_df = pd.DataFrame(
        [
            {"skill": "sql", "postings": 116, "share_pct": 49.8},
            {"skill": "python", "postings": 110, "share_pct": 47.2},
        ]
    )
    company_df = pd.DataFrame(
        [
            {"company": "EXL", "postings": 4, "top_skill": "sql"},
            {"company": "IBM", "postings": 3, "top_skill": "sql"},
        ]
    )
    kpis = dashboard.compute_kpis(top_skills_df, company_df)
    assert kpis == {
        "total_postings": 7,
        "distinct_companies": 2,
        "top_skill": "sql",
        "sql_share_pct": 49.8,
    }

    empty_kpis = dashboard.compute_kpis(pd.DataFrame(), pd.DataFrame())
    assert empty_kpis == {
        "total_postings": 0,
        "distinct_companies": 0,
        "top_skill": "N/A",
        "sql_share_pct": 0.0,
    }


def test_filter_city_skills_handles_all_subset_and_empty():
    city_df = pd.DataFrame(
        [
            {"city": "Bengaluru", "skill": "sql", "postings": 10},
            {"city": "Bengaluru", "skill": "git", "postings": 2},
            {"city": "Hyderabad", "skill": "python", "postings": 8},
        ]
    )

    all_cities = dashboard.filter_city_skills(city_df, selected_cities=[], min_postings=1)
    assert len(all_cities) == 3

    subset = dashboard.filter_city_skills(
        city_df, selected_cities=["Bengaluru"], min_postings=5
    )
    assert list(subset["skill"]) == ["sql"]

    empty = dashboard.filter_city_skills(
        city_df, selected_cities=["Hyderabad"], min_postings=50
    )
    assert empty.empty


def test_filter_companies_handles_threshold_and_empty():
    company_df = pd.DataFrame(
        [
            {"company": "EXL", "postings": 4, "top_skill": "sql"},
            {"company": "IBM", "postings": 3, "top_skill": "sql"},
            {"company": "Acme", "postings": 1, "top_skill": "excel"},
        ]
    )
    filtered = dashboard.filter_companies(company_df, min_postings=3)
    assert list(filtered["company"]) == ["EXL", "IBM"]

    empty = dashboard.filter_companies(company_df, min_postings=10)
    assert empty.empty


def test_queries_read_only_from_views_never_raw_tables():
    all_sql = "\n".join(dashboard.VIEW_QUERIES.values()).lower()
    for view_name in (
        "v_top_skills",
        "v_postings_weekly",
        "v_top_skills_by_city",
        "v_company_hiring",
    ):
        assert view_name in all_sql
    assert "raw_jobs" not in all_sql
    assert "job_skills" not in all_sql
