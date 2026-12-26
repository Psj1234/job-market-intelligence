from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.transform.skills import extract_job_skills

SELECT_JOBS_SQL = text("SELECT id, title, description FROM raw_jobs ORDER BY id;")

INSERT_SKILL_SQL = text(
    """
    INSERT INTO job_skills (job_id, skill)
    VALUES (:job_id, :skill)
    ON CONFLICT (job_id, skill) DO NOTHING
    RETURNING job_id;
    """
)


def run() -> None:
    engine = create_engine(DATABASE_URL)
    total_jobs = 0
    jobs_with_skills = 0
    total_pairs = 0
    title_only_pairs = 0
    inserted_rows = 0

    try:
        with engine.begin() as conn:
            jobs = conn.execute(SELECT_JOBS_SQL).fetchall()
            total_jobs = len(jobs)

            for job_id, title, description in jobs:
                all_skills, title_only = extract_job_skills(title, description)
                if all_skills:
                    jobs_with_skills += 1
                total_pairs += len(all_skills)
                title_only_pairs += len(title_only)

                for skill in sorted(all_skills):
                    result = conn.execute(
                        INSERT_SKILL_SQL,
                        {"job_id": job_id, "skill": skill},
                    )
                    if result.first() is not None:
                        inserted_rows += 1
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


if __name__ == "__main__":
    run()
