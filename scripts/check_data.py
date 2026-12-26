from pathlib import Path
import re
import sys
from typing import Any

from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATABASE_URL  # noqa: E402

CHECKS_PATH = PROJECT_ROOT / "sql" / "checks.sql"
CHECK_HEADER_RE = re.compile(r"^\s*--\s*check:\s*(\S+)\s*$", re.MULTILINE)


def parse_checks(sql_text: str) -> list[tuple[str, str]]:
    """Parse '-- check: <name>' tagged SELECT blocks from a SQL file."""
    matches = list(CHECK_HEADER_RE.finditer(sql_text))
    checks: list[tuple[str, str]] = []

    for idx, match in enumerate(matches):
        name = match.group(1)
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(sql_text)
        query = sql_text[start:end].strip()
        if query:
            checks.append((name, query))

    return checks


def run_checks(engine: Any, checks: list[tuple[str, str]]) -> int:
    """Run every check query; print PASS/FAIL and return 0 if all pass else 1."""
    failed = 0
    with engine.connect() as conn:
        for name, query in checks:
            violations = conn.execute(text(query)).scalar()
            if violations == 0:
                print(f"PASS {name} (0 violations)")
            else:
                print(f"FAIL {name} ({violations} violations)")
                failed += 1
    return 1 if failed else 0


def main() -> int:
    sql_text = CHECKS_PATH.read_text(encoding="utf-8")
    checks = parse_checks(sql_text)
    if not checks:
        print("FAIL no checks found in sql/checks.sql")
        return 1

    engine = create_engine(DATABASE_URL)
    try:
        return run_checks(engine, checks)
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
