from pathlib import Path
import sys
from typing import Any

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

DELETE_EXPIRED_RESUMES_SQL = text(
    """
    DELETE FROM resumes
    WHERE expires_at < NOW();
    """
)


def cleanup_expired_resumes(engine: Any) -> int:
    """Delete expired resume PDF rows while preserving extracted user_skills."""
    with engine.begin() as conn:
        result = conn.execute(DELETE_EXPIRED_RESUMES_SQL)
        return int(result.rowcount or 0)


def main() -> None:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    try:
        deleted = cleanup_expired_resumes(engine)
    finally:
        engine.dispose()
    print(f"Expired resumes deleted: {deleted}")


if __name__ == "__main__":
    main()
