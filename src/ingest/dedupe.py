import re
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import text

_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]+")
_WHITESPACE_RE = re.compile(r"\s+")


def _normalise_text(value: str | None) -> str:
    if not value:
        return ""
    lowered = value.lower()
    stripped = _NON_ALNUM_RE.sub(" ", lowered)
    return _WHITESPACE_RE.sub(" ", stripped).strip()


def dedupe_key_url(url: str | None) -> str | None:
    """Return normalised scheme://host/path for dedupe, ignoring redirect wrappers."""
    if not url or not isinstance(url, str):
        return None
    raw = url.strip()
    if not raw:
        return None
    parsed = urlparse(raw)
    if not parsed.scheme or not parsed.netloc:
        return None
    host = parsed.netloc.lower()
    path = parsed.path.rstrip("/")
    # freehire wraps outbound links in per-slug redirects that never match JSearch URLs.
    if host.endswith("freehire.me") and path.startswith("/api/v1/go/"):
        return None
    return f"{parsed.scheme.lower()}://{host}{path}"


def dedupe_key_tcl(
    title: str | None,
    company: str | None,
    location: str | None,
) -> tuple[str, str, str] | None:
    """Return normalised (title, company, location) tuple for cross-source dedupe."""
    norm_title = _normalise_text(title)
    norm_company = _normalise_text(company)
    norm_location = _normalise_text(location)
    if not norm_title or not norm_company:
        return None
    return (norm_title, norm_company, norm_location)


def load_existing_dedupe_index(
    conn: Any,
) -> tuple[dict[str, int], dict[tuple[str, str, str], int]]:
    """Build in-memory URL and (title, company, location) lookup maps from raw_jobs."""
    rows = conn.execute(
        text("SELECT id, url, title, company, location FROM raw_jobs ORDER BY id;")
    ).fetchall()
    by_url: dict[str, int] = {}
    by_tcl: dict[tuple[str, str, str], int] = {}
    for job_id, url, title, company, location in rows:
        u_key = dedupe_key_url(url)
        if u_key and u_key not in by_url:
            by_url[u_key] = job_id
        t_key = dedupe_key_tcl(title, company, location)
        if t_key and t_key not in by_tcl:
            by_tcl[t_key] = job_id
    return by_url, by_tcl
