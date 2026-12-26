from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any

import altair as alt
import pandas as pd
from sqlalchemy import create_engine, text
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL as CONFIG_DATABASE_URL  # noqa: E402

VIEW_QUERIES: dict[str, str] = {
    "top_skills": (
        "SELECT skill, postings, share_pct "
        "FROM v_top_skills "
        "ORDER BY postings DESC, skill ASC;"
    ),
    "postings_weekly": (
        "SELECT week, postings "
        "FROM v_postings_weekly "
        "ORDER BY week ASC;"
    ),
    "city_skills": (
        "SELECT city, skill, postings "
        "FROM v_top_skills_by_city "
        "ORDER BY city ASC, postings DESC, skill ASC;"
    ),
    "company_hiring": (
        "SELECT company, postings, top_skill "
        "FROM v_company_hiring "
        "ORDER BY postings DESC, company ASC;"
    ),
}


def normalise_database_url(url: str) -> str:
    """Ensure SQLAlchemy uses the psycopg2 driver for Postgres URLs."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://") :]
    return url


def get_database_url() -> str:
    """Read DATABASE_URL from Streamlit Secrets first, falling back to src.config."""
    try:
        secret_url = st.secrets.get("DATABASE_URL")
    except Exception:
        secret_url = None

    raw_url = secret_url or CONFIG_DATABASE_URL
    return normalise_database_url(str(raw_url))


@st.cache_resource
def _get_engine(database_url: str) -> Any:
    return create_engine(database_url, pool_pre_ping=True)


@st.cache_data(ttl=3600)
def load_view(query_key: str, database_url: str) -> pd.DataFrame:
    """Load one analytics view into a cached DataFrame (1-hour TTL)."""
    sql = VIEW_QUERIES[query_key]
    engine = _get_engine(database_url)
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


@st.cache_data(ttl=3600)
def load_last_successful_run(database_url: str) -> datetime | None:
    """Return the latest successful pipeline run timestamp from ingest_runs."""
    engine = _get_engine(database_url)
    try:
        with engine.connect() as conn:
            return conn.execute(
                text(
                    "SELECT MAX(finished_at) FROM ingest_runs "
                    "WHERE status = 'success';"
                )
            ).scalar()
    except Exception:
        return None


def format_last_run(last_run: datetime | None) -> str:
    """Format the pipeline freshness caption safely."""
    if last_run is None:
        return "No successful run logged yet."
    if last_run.tzinfo is not None:
        utc_ts = last_run.astimezone(timezone.utc)
    else:
        utc_ts = last_run.replace(tzinfo=timezone.utc)
    return f"Last successful pipeline run: {utc_ts.strftime('%Y-%m-%d %H:%M:%S')} UTC"


def compute_kpis(
    top_skills_df: pd.DataFrame,
    company_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute top-row KPIs strictly from the summary views."""
    total_postings = (
        int(company_df["postings"].sum())
        if not company_df.empty and "postings" in company_df.columns
        else 0
    )
    distinct_companies = int(len(company_df)) if not company_df.empty else 0

    if not top_skills_df.empty and "skill" in top_skills_df.columns:
        ordered = top_skills_df.sort_values(
            by=["postings", "skill"],
            ascending=[False, True],
        )
        top_skill = str(ordered.iloc[0]["skill"])
        sql_rows = top_skills_df.loc[
            top_skills_df["skill"].str.lower() == "sql", "share_pct"
        ]
        sql_share_pct = float(sql_rows.iloc[0]) if not sql_rows.empty else 0.0
    else:
        top_skill = "N/A"
        sql_share_pct = 0.0

    return {
        "total_postings": total_postings,
        "distinct_companies": distinct_companies,
        "top_skill": top_skill,
        "sql_share_pct": sql_share_pct,
    }


def filter_city_skills(
    city_df: pd.DataFrame,
    selected_cities: list[str],
    min_postings: int,
) -> pd.DataFrame:
    """Filter v_top_skills_by_city by selected cities and minimum postings."""
    if city_df.empty:
        return city_df.copy()

    filtered = city_df.copy()
    if selected_cities:
        filtered = filtered[filtered["city"].isin(selected_cities)]
    filtered = filtered[filtered["postings"] >= min_postings]
    return filtered


def filter_companies(
    company_df: pd.DataFrame,
    min_postings: int,
) -> pd.DataFrame:
    """Filter v_company_hiring by minimum postings."""
    if company_df.empty:
        return company_df.copy()
    return company_df[company_df["postings"] >= min_postings].copy()


def _render_top_skills_chart(top_skills_df: pd.DataFrame) -> None:
    st.subheader("Top 15 Skills in Demand")
    if top_skills_df.empty:
        st.info("No skill summary data is available yet.")
        return

    chart_df = top_skills_df.head(15).copy()
    top_row = chart_df.iloc[0]
    st.caption(
        f"{top_row['skill'].upper()} leads demand, appearing in {top_row['share_pct']:.1f}% of tracked postings."
    )
    chart = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=alt.X("postings:Q", title="Job postings"),
            y=alt.Y("skill:N", sort="-x", title="Skill"),
            tooltip=["skill:N", "postings:Q", "share_pct:Q"],
        )
        .properties(height=420)
    )
    st.altair_chart(chart, width="stretch")


def _render_weekly_postings_chart(weekly_df: pd.DataFrame) -> None:
    st.subheader("Weekly Job Postings")
    if weekly_df.empty:
        st.info("No weekly posting dates are available yet.")
        return

    chart_df = weekly_df.copy()
    chart_df["week"] = pd.to_datetime(chart_df["week"])
    peak = chart_df.loc[chart_df["postings"].idxmax()]
    st.caption(
        f"Posting volume peaked at {int(peak['postings'])} jobs in the week of {peak['week'].date()}."
    )
    chart = (
        alt.Chart(chart_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("week:T", title="Week starting"),
            y=alt.Y("postings:Q", title="Job postings"),
            tooltip=[
                alt.Tooltip("week:T", title="Week"),
                alt.Tooltip("postings:Q", title="Postings"),
            ],
        )
        .properties(height=320)
    )
    st.altair_chart(chart, width="stretch")


def _render_city_skills_chart(
    filtered_city_df: pd.DataFrame,
    selected_cities: list[str],
    min_postings: int,
) -> None:
    st.subheader("Top Skills by Selected City")
    if filtered_city_df.empty:
        st.info(
            "No city-skill rows match your current filters. "
            "Try lowering the minimum postings slider or clearing the city selection."
        )
        return

    grouped = (
        filtered_city_df.groupby("skill", as_index=False)["postings"]
        .sum()
        .sort_values(by=["postings", "skill"], ascending=[False, True])
        .head(15)
    )
    city_label = ", ".join(selected_cities) if selected_cities else "all cities"
    lead = grouped.iloc[0]
    st.caption(
        f"Across {city_label} (min {min_postings} postings), {lead['skill']} leads with {int(lead['postings'])} postings."
    )
    chart = (
        alt.Chart(grouped)
        .mark_bar()
        .encode(
            x=alt.X("postings:Q", title="Job postings"),
            y=alt.Y("skill:N", sort="-x", title="Skill"),
            tooltip=["skill:N", "postings:Q"],
        )
        .properties(height=380)
    )
    st.altair_chart(chart, width="stretch")


def _render_company_table(
    filtered_company_df: pd.DataFrame,
    min_postings: int,
) -> None:
    st.subheader("Companies Hiring")
    if filtered_company_df.empty:
        st.info(
            f"No companies match minimum postings >= {min_postings}. "
            "Lower the slider in the sidebar to see hiring companies."
        )
        return

    st.caption(
        f"Showing {len(filtered_company_df)} companies with at least {min_postings} postings, paired with each company's top skill."
    )
    st.dataframe(
        filtered_company_df.reset_index(drop=True),
        width="stretch",
        hide_index=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="India Data Job Market Intelligence",
        layout="wide",
    )
    st.title("India Data Job Market Intelligence")
    st.write(
        "Live analytics over India data-role job postings served strictly from PostgreSQL views."
    )

    database_url = get_database_url()
    last_run = load_last_successful_run(database_url)
    st.caption(format_last_run(last_run))

    top_skills_df = load_view("top_skills", database_url)
    weekly_df = load_view("postings_weekly", database_url)
    city_df = load_view("city_skills", database_url)
    company_df = load_view("company_hiring", database_url)

    city_options = (
        sorted(city_df["city"].dropna().unique().tolist())
        if not city_df.empty
        else []
    )
    max_city = int(city_df["postings"].max()) if not city_df.empty else 1
    max_company = int(company_df["postings"].max()) if not company_df.empty else 1
    slider_max = max(10, max_city, max_company)

    st.sidebar.header("Filters")
    selected_cities = st.sidebar.multiselect(
        "City",
        options=city_options,
        default=[],
        help="Leave empty to include all cities.",
    )
    min_postings = st.sidebar.slider(
        "Minimum postings",
        min_value=1,
        max_value=slider_max,
        value=1,
        step=1,
        help="Applies to the Top Skills by Selected City chart and the Companies Hiring table.",
    )

    kpis = compute_kpis(top_skills_df, company_df)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total postings", f"{kpis['total_postings']:,}")
    col2.metric("Distinct companies", f"{kpis['distinct_companies']:,}")
    col3.metric("Top skill", kpis["top_skill"])
    col4.metric("SQL share", f"{kpis['sql_share_pct']:.1f}%")

    st.divider()
    left, right = st.columns(2)
    with left:
        _render_top_skills_chart(top_skills_df)
    with right:
        _render_weekly_postings_chart(weekly_df)

    st.divider()
    filtered_city_df = filter_city_skills(city_df, selected_cities, min_postings)
    filtered_company_df = filter_companies(company_df, min_postings)

    _render_city_skills_chart(filtered_city_df, selected_cities, min_postings)
    st.divider()
    _render_company_table(filtered_company_df, min_postings)


if __name__ == "__main__":
    main()
