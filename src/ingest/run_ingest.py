import argparse
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.ingest.jsearch import fetch_page, normalise

QUERIES = [
    "data analyst",
    "data scientist",
    "business analyst",
    "analytics engineer",
]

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
        description="Fetch data-role job postings in India from JSearch and store them in raw_jobs."
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=5,
        help="Number of result pages per query (1-20, default: 5).",
    )
    args = parser.parse_args(argv)
    if not 1 <= args.pages <= 20:
        parser.error("--pages must be between 1 and 20.")
    return args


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


def run(pages: int = 5) -> None:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    credits_used = 0
    total_fetched = 0
    total_upserted = 0

    try:
        for keyword in QUERIES:
            full_query = f"{keyword} jobs in India"
            started_at = datetime.now(timezone.utc)
            fetched = 0
            upserted = 0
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
                    valid_rows.append(row)

                upserted = upsert_jobs(engine, valid_rows)
                finished_at = datetime.now(timezone.utc)
                log_ingest_run(
                    engine,
                    started_at=started_at,
                    finished_at=finished_at,
                    source="jsearch",
                    query=full_query,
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
                        query=full_query,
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

            summary = (
                f"Query '{full_query}': fetched {fetched}, upserted {upserted}"
            )
            if skipped:
                summary += f", skipped {skipped} (missing job_id)"
            print(summary)
    finally:
        engine.dispose()

    print(
        f"Done. Total fetched: {total_fetched}, total upserted: {total_upserted}."
    )
    print(f"Estimated credits used: {credits_used}")


def main() -> None:
    args = parse_args()
    run(pages=args.pages)


if __name__ == "__main__":
    main()
