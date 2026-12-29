from pathlib import Path
import sys

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

MIGRATION_PATH = PROJECT_ROOT / "sql" / "005_resumes.sql"


def run_migration() -> None:
    sql_text = MIGRATION_PATH.read_text(encoding="utf-8")
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    try:
        with engine.begin() as conn:
            conn.execute(text(sql_text))
            resume_count = conn.execute(text("SELECT COUNT(*) FROM resumes;")).scalar()
            skill_count = conn.execute(text("SELECT COUNT(*) FROM user_skills;")).scalar()
    finally:
        engine.dispose()

    print(f"Migration applied from {MIGRATION_PATH.name}.")
    print(f"resumes row count: {resume_count}, user_skills row count: {skill_count}")


if __name__ == "__main__":
    run_migration()
