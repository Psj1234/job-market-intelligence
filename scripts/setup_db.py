from pathlib import Path
import sys

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

SCHEMA_PATH = PROJECT_ROOT / "sql" / "001_schema.sql"


def setup_db() -> list[str]:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    engine = create_engine(DATABASE_URL)

    with engine.begin() as conn:
        conn.execute(text(schema_sql))
        rows = conn.execute(
            text(
                "SELECT tablename FROM pg_tables "
                "WHERE schemaname = 'public' ORDER BY tablename;"
            )
        )
        tables = [row[0] for row in rows]

    engine.dispose()
    return tables


if __name__ == "__main__":
    found_tables = setup_db()
    print(f"Schema applied from {SCHEMA_PATH.name}.")
    print("Tables in public schema:", ", ".join(found_tables))
