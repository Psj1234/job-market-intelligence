from datetime import datetime, timezone
from typing import Any

from psycopg2.extras import execute_values
from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.transform.skills import extract_job_skills

SELECT_JOBS_SQL = text("SELECT id, title, description FROM raw_jobs ORDER BY id;")

LOG_SKILLS_RUN_SQL = text(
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


def log_skills_run(
    engine: Any,
    *,
    started_at: datetime,
    finished_at: datetime,
    rows_fetched: int,
    rows_upserted: int,
    status: str,
    error: str | None = None,
) -> None:
    """Write one skill-enrichment run record into ingest_runs."""
    with engine.begin() as conn:
        conn.execute(
            LOG_SKILLS_RUN_SQL,
            {
                "started_at": started_at,
                "finished_at": finished_at,
                "source": "skills",
                "query": "all_jobs",
                "rows_fetched": rows_fetched,
                "rows_upserted": rows_upserted,
                "status": status,
                "error": error,
            },
        )


def run() -> None:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    started_at = datetime.now(timezone.utc)
    total_jobs = 0
    jobs_with_skills = 0
    total_pairs = 0
    title_only_pairs = 0
    inserted_rows = 0

    try:
        with engine.begin() as conn:
            jobs = conn.execute(SELECT_JOBS_SQL).fetchall()
            total_jobs = len(jobs)

            pairs: list[tuple[int, str]] = []
            for job_id, title, description in jobs:
                all_skills, title_only = extract_job_skills(title, description)
                if all_skills:
                    jobs_with_skills += 1
                total_pairs += len(all_skills)
                title_only_pairs += len(title_only)
                for skill in sorted(all_skills):
                    pairs.append((job_id, skill))

            if pairs:
                raw_conn = conn.connection.driver_connection
                with raw_conn.cursor() as cur:
                    returned = execute_values(
                        cur,
                        "INSERT INTO job_skills (job_id, skill) VALUES %s "
                        "ON CONFLICT (job_id, skill) DO NOTHING RETURNING job_id",
                        pairs,
                        page_size=500,
                        fetch=True,
                    )
                    inserted_rows = len(returned)

        log_skills_run(
            engine,
            started_at=started_at,
            finished_at=datetime.now(timezone.utc),
            rows_fetched=total_jobs,
            rows_upserted=inserted_rows,
            status="success",
            error=None,
        )
    except Exception as exc:
        safe_error = f"{type(exc).__name__}: {str(exc)[:300]}"
        try:
            log_skills_run(
                engine,
                started_at=started_at,
                finished_at=datetime.now(timezone.utc),
                rows_fetched=total_jobs,
                rows_upserted=inserted_rows,
                status="failed",
                error=safe_error,
            )
        except Exception:
            pass
        raise
    finally:
        engine.dispose()

    job_share = (jobs_with_skills / total_jobs * 100.0) if total_jobs else 0.0
    title_only_share = (
        title_only_pairs / total_pairs * 100.0 if total_pairs else 0.0
    )

    print(f"Jobs scanned: {total_jobs}")
    print(f"Skill pairs extracted: {total_pairs}")
    print(f"Skill rows newly inserted: {inserted_rows}")
    print(
        f"Jobs with at least one skill: {jobs_with_skills} / {total_jobs} ({job_share:.1f}%)"
    )
    print(
        f"Skills found only in title: {title_only_pairs} / {total_pairs} ({title_only_share:.1f}%)"
    )
    if inserted_rows > 0:
        from src.api.cache import bump_cache_version

        if bump_cache_version():
            print("Cache invalidated (global version bumped).")


if __name__ == "__main__":
    run()
