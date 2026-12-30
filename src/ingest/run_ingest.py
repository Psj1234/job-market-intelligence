import argparse
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.ingest.categories import CATEGORIES, get_weekly_jsearch_categories
from src.ingest.dedupe import (
    dedupe_key_tcl,
    dedupe_key_url,
    load_existing_dedupe_index,
)
from src.ingest.jsearch import fetch_page, normalise

QUERIES = CATEGORIES["data_analytics"]

UPSERT_SQL = text(
    """
    INSERT INTO raw_jobs (
        source,
        source_job_id,
        title,
        company,
        location,
        description,
        salary_min,
        salary_max,
        category,
        job_type,
        posted_at,
        url,
        fetched_at
    ) VALUES (
        :source,
        :source_job_id,
        :title,
        :company,
        :location,
        :description,
        :salary_min,
        :salary_max,
        :category,
        :job_type,
        :posted_at,
        :url,
        NOW()
    )
    ON CONFLICT (source, source_job_id) DO UPDATE SET
        title = EXCLUDED.title,
        company = EXCLUDED.company,
        location = EXCLUDED.location,
        description = EXCLUDED.description,
        salary_min = EXCLUDED.salary_min,
        salary_max = EXCLUDED.salary_max,
        category = EXCLUDED.category,
        job_type = EXCLUDED.job_type,
        posted_at = EXCLUDED.posted_at,
        url = EXCLUDED.url,
        fetched_at = NOW();
    """
)

LOG_RUN_SQL = text(
    """
    INSERT INTO ingest_runs (
        started_at,
        finished_at,
        source,
        query,
        rows_fetched,
        rows_upserted,
        status,
        error
    ) VALUES (
        :started_at,
        :finished_at,
        :source,
        :query,
        :rows_fetched,
        :rows_upserted,
        :status,
        :error
    );
    """
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch job postings in India from JSearch and store them in raw_jobs."
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=5,
        help="Number of result pages per query (1-20, default: 5).",
    )
    parser.add_argument(
        "--categories",
        type=str,
        default=None,
        help="Comma-separated category names to fetch (default: data_analytics).",
    )
    parser.add_argument(
        "--rotate-weekly",
        action="store_true",
        help="Fetch the 2 rotating JSearch categories assigned to the current ISO week.",
    )
    args = parser.parse_args(argv)
    if not 1 <= args.pages <= 20:
        parser.error("--pages must be between 1 and 20.")
    if args.categories and args.rotate_weekly:
        parser.error("Use either --categories or --rotate-weekly, not both.")
    return args


def _resolve_categories(
    selected_categories: list[str] | None = None,
    rotate_weekly: bool = False,
) -> list[str]:
    if rotate_weekly:
        return get_weekly_jsearch_categories()
    if selected_categories:
        unknown = [c for c in selected_categories if c not in CATEGORIES]
        if unknown:
            raise ValueError(f"Unknown category names: {', '.join(unknown)}")
        return selected_categories
    return ["data_analytics"]


def _load_existing_source_ids(conn: Any) -> set[tuple[str, str]]:
    rows = conn.execute(text("SELECT source, source_job_id FROM raw_jobs;")).fetchall()
    return {(r[0], r[1]) for r in rows}


def upsert_jobs(engine: Any, rows: list[dict[str, Any]]) -> int:
    """Upsert normalised job dicts into raw_jobs inside a single transaction."""
    if not rows:
        return 0

    unique_rows: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key = (row["source"], row["source_job_id"])
        unique_rows[key] = row

    values = list(unique_rows.values())
    with engine.begin() as conn:
        conn.execute(UPSERT_SQL, values)

    return len(values)


def log_ingest_run(
    engine: Any,
    *,
    started_at: datetime,
    finished_at: datetime,
    source: str,
    query: str,
    rows_fetched: int,
    rows_upserted: int,
    status: str,
    error: str | None = None,
) -> None:
    """Write one pipeline run record into ingest_runs."""
    with engine.begin() as conn:
        conn.execute(
            LOG_RUN_SQL,
            {
                "started_at": started_at,
                "finished_at": finished_at,
                "source": source,
                "query": query,
                "rows_fetched": rows_fetched,
                "rows_upserted": rows_upserted,
                "status": status,
                "error": error,
            },
        )


def run(
    pages: int = 5,
    selected_categories: list[str] | None = None,
    rotate_weekly: bool = False,
) -> None:
    categories_to_run = _resolve_categories(
        selected_categories=selected_categories,
        rotate_weekly=rotate_weekly,
    )
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    credits_used = 0
    total_fetched = 0
    total_upserted = 0
    total_deduped = 0

    try:
        with engine.connect() as conn:
            by_url, by_tcl = load_existing_dedupe_index(conn)
            existing_source_ids = _load_existing_source_ids(conn)

        query_plan: list[tuple[str, str]] = [
            (cat, keyword)
            for cat in categories_to_run
            for keyword in CATEGORIES[cat]
        ]

        print(f"JSearch categories: {', '.join(categories_to_run)}")
        for category_name, keyword in query_plan:
            full_query = f"{keyword} jobs in India"
            started_at = datetime.now(timezone.utc)
            fetched = 0
            upserted = 0
            deduped = 0
            try:
                raw_jobs = fetch_page(full_query, num_pages=pages)
                credits_used += pages

                fetched = len(raw_jobs)
                valid_rows: list[dict[str, Any]] = []
                skipped = 0
                for raw_job in raw_jobs:
                    row = normalise(raw_job)
                    job_id = row.get("source_job_id")
                    if job_id is None or str(job_id).strip() == "":
                        skipped += 1
                        continue

                    row["category"] = category_name
                    row["job_type"] = raw_job.get("job_employment_type")

                    src_key = (row["source"], str(job_id))
                    u_key = dedupe_key_url(row.get("url"))
                    t_key = dedupe_key_tcl(
                        row.get("title"), row.get("company"), row.get("location")
                    )

                    if src_key not in existing_source_ids:
                        if (u_key and u_key in by_url) or (t_key and t_key in by_tcl):
                            deduped += 1
                            continue
                        existing_source_ids.add(src_key)
                        if u_key:
                            by_url[u_key] = -1
                        if t_key:
                            by_tcl[t_key] = -1

                    valid_rows.append(row)

                upserted = upsert_jobs(engine, valid_rows)
                finished_at = datetime.now(timezone.utc)
                log_ingest_run(
                    engine,
                    started_at=started_at,
                    finished_at=finished_at,
                    source="jsearch",
                    query=f"{category_name}:{full_query}",
                    rows_fetched=fetched,
                    rows_upserted=upserted,
                    status="success",
                    error=None,
                )
            except Exception as exc:
                finished_at = datetime.now(timezone.utc)
                safe_error = f"{type(exc).__name__}: {str(exc)[:300]}"
                try:
                    log_ingest_run(
                        engine,
                        started_at=started_at,
                        finished_at=finished_at,
                        source="jsearch",
                        query=f"{category_name}:{full_query}",
                        rows_fetched=fetched,
                        rows_upserted=upserted,
                        status="failed",
                        error=safe_error,
                    )
                except Exception:
                    pass
                raise

            total_fetched += fetched
            total_upserted += upserted
            total_deduped += deduped

            summary = (
                f"Query [{category_name}] '{full_query}': "
                f"fetched {fetched}, upserted {upserted}"
            )
            if deduped:
                summary += f", deduped {deduped}"
            if skipped:
                summary += f", skipped {skipped} (missing job_id)"
            print(summary)
    finally:
        engine.dispose()

    print(
        f"Done. Total fetched: {total_fetched}, total upserted: {total_upserted}, "
        f"total deduped: {total_deduped}."
    )
    print(f"Estimated credits used: {credits_used}")
    if total_upserted > 0:
        from src.api.cache import bump_cache_version

        if bump_cache_version():
            print("Cache invalidated (global version bumped).")


def main() -> None:
    args = parse_args()
    selected = (
        [c.strip() for c in args.categories.split(",") if c.strip()]
        if args.categories
        else None
    )
    run(
        pages=args.pages,
        selected_categories=selected,
        rotate_weekly=args.rotate_weekly,
    )


if __name__ == "__main__":
    main()
