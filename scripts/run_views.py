from pathlib import Path
import sys

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

VIEWS_PATH = PROJECT_ROOT / "sql" / "002_views.sql"


def apply_views() -> list[str]:
    views_sql = VIEWS_PATH.read_text(encoding="utf-8")
    engine = create_engine(DATABASE_URL)

    try:
        with engine.begin() as conn:
            conn.execute(text(views_sql))
            rows = conn.execute(
                text(
                    "SELECT viewname FROM pg_views "
                    "WHERE schemaname = 'public' ORDER BY viewname;"
                )
            )
            views = [row[0] for row in rows]
    finally:
        engine.dispose()

    return views


if __name__ == "__main__":
    applied = apply_views()
    print(f"Views applied from {VIEWS_PATH.name}.")
    print("Views in public schema:", ", ".join(applied))
