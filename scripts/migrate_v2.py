from pathlib import Path
import sys

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

MIGRATION_PATH = PROJECT_ROOT / "sql" / "003_v2_categories.sql"


def run_migration() -> None:
    sql_text = MIGRATION_PATH.read_text(encoding="utf-8")
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    try:
        with engine.begin() as conn:
            conn.execute(text(sql_text))
            cats = conn.execute(
                text(
                    "SELECT category, COUNT(*) FROM raw_jobs "
                    "GROUP BY 1 ORDER BY 2 DESC;"
                )
            ).fetchall()
            types = conn.execute(
                text(
                    "SELECT job_type, COUNT(*) FROM raw_jobs "
                    "GROUP BY 1 ORDER BY 2 DESC;"
                )
            ).fetchall()
    finally:
        engine.dispose()

    print(f"Migration applied from {MIGRATION_PATH.name}.")
    print("Categories:", [(r[0], r[1]) for r in cats])
    print("Job types:", [(r[0], r[1]) for r in types])


if __name__ == "__main__":
    run_migration()
