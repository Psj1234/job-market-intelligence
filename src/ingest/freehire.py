import argparse
from datetime import datetime, timezone
import html
import re
import time
from typing import Any

from psycopg2.extras import execute_values
import requests
from sqlalchemy import create_engine, text

from src.config import DATABASE_URL
from src.ingest.categories import FREEHIRE_QUERIES
from src.ingest.dedupe import dedupe_key_tcl, dedupe_key_url, load_existing_dedupe_index
from src.transform.skills import normalise_skill

BASE_URL = "https://freehire.me/api/v1/jobs/search"
PAGE_SIZE = 100
REQUEST_TIMEOUT_SECONDS = 60
RETRY_WAIT_SECONDS = 2

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")

LOG_RUN_SQL = text(
    """
    INSERT INTO ingest_runs (
        started_at, finished_at, source, query,
        rows_fetched, rows_upserted, status, error
    ) VALUES (
        :started_at, :finished_at, :source, :query,
        :rows_fetched, :rows_upserted, :status, :error
    );
    """
)


def strip_html(raw: str | None) -> str:
    """Convert HTML job descriptions into clean plain text."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    no_tags = _TAG_RE.sub(" ", unescaped)
    return _WS_RE.sub(" ", no_tags).strip()


def fetch_freehire_jobs(
    query: str,
    limit: int = 100,
    countries: str = "IN",
) -> list[dict[str, Any]]:
    """Fetch up to `limit` jobs from freehire.me using offset pagination."""
    collected: list[dict[str, Any]] = []
    offset = 0

    while len(collected) < limit:
        batch_limit = min(PAGE_SIZE, limit - len(collected))
        params = {
            "q": query,
            "countries": countries,
            "limit": batch_limit,
            "offset": offset,
        }
        payload: dict[str, Any] | None = None
        for attempt in range(2):
            try:
                resp = requests.get(
                    BASE_URL,
                    params=params,
                    timeout=REQUEST_TIMEOUT_SECONDS,
                )
            except requests.RequestException:
                if attempt == 0:
                    time.sleep(RETRY_WAIT_SECONDS)
                    continue
                raise RuntimeError("freehire API request failed after retry.") from None

            if resp.status_code == 429 or 500 <= resp.status_code < 600:
                if attempt == 0:
                    time.sleep(RETRY_WAIT_SECONDS)
                    continue
                raise RuntimeError(
                    f"freehire API request failed with HTTP {resp.status_code} after retry."
                )
            if resp.status_code >= 400:
                raise RuntimeError(f"freehire API request failed with HTTP {resp.status_code}.")
            payload = resp.json()
            break

        if not payload:
            break
        batch = list(payload.get("data") or [])
        if not batch:
            break

        collected.extend(batch)
        meta = payload.get("meta") or {}
        total = meta.get("total")
        offset += len(batch)
        if total is not None and offset >= int(total):
            break

    return collected[:limit]


def normalise_freehire(
    job: dict[str, Any],
    fallback_category: str,
) -> tuple[dict[str, Any], list[str]]:
    """Map one freehire job dict into (raw_jobs row dict, normalised skills list)."""
    cities = job.get("cities") or []
    location = cities[0] if cities and cities[0] else job.get("location")
    category = job.get("category") or fallback_category
    raw_skills = job.get("skills") or []

    skills_set: set[str] = set()
    for raw_skill in raw_skills:
        norm = normalise_skill(raw_skill)
        if norm:
            skills_set.add(norm)

    row = {
        "source": "freehire",
        "source_job_id": job.get("public_slug"),
        "title": job.get("title"),
        "company": job.get("company"),
        "location": location,
        "description": strip_html(job.get("description")),
        "salary_min": None,
        "salary_max": None,
        "category": category,
        "job_type": None,
        "posted_at": job.get("posted_at"),
        "url": job.get("apply_url") or job.get("url") or None,
    }
    return row, sorted(skills_set)


def _log_run(
    engine: Any,
    started_at: datetime,
    finished_at: datetime,
    query: str,
    rows_fetched: int,
    rows_upserted: int,
    status: str,
    error: str | None = None,
) -> None:
    with engine.begin() as conn:
        conn.execute(
            LOG_RUN_SQL,
            {
                "started_at": started_at,
                "finished_at": finished_at,
                "source": "freehire",
                "query": query,
                "rows_fetched": rows_fetched,
                "rows_upserted": rows_upserted,
                "status": status,
                "error": error,
            },
        )


def run_freehire_ingest(
    limit_per_category: int = 100,
    selected_categories: list[str] | None = None,
) -> None:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    cats = selected_categories or list(FREEHIRE_QUERIES.keys())

    try:
        with engine.connect() as conn:
            by_url, by_tcl = load_existing_dedupe_index(conn)

        total_fetched = 0
        total_inserted = 0
        total_merged_dups = 0

        for cat in cats:
            query = FREEHIRE_QUERIES[cat]
            started_at = datetime.now(timezone.utc)
            fetched = 0
            inserted = 0
            merged_dups = 0

            try:
                raw_jobs = fetch_freehire_jobs(query, limit=limit_per_category)
                fetched = len(raw_jobs)

                new_rows_by_slug: dict[str, tuple[dict[str, Any], list[str]]] = {}
                dup_skill_pairs: list[tuple[int, str]] = []

                for raw_job in raw_jobs:
                    row, norm_skills = normalise_freehire(raw_job, fallback_category=cat)
                    slug = row.get("source_job_id")
                    if not slug or not str(slug).strip():
                        continue

                    u_key = dedupe_key_url(row.get("url"))
                    t_key = dedupe_key_tcl(row.get("title"), row.get("company"), row.get("location"))

                    existing_id = (
                        (by_url.get(u_key) if u_key else None)
                        or (by_tcl.get(t_key) if t_key else None)
                    )
                    if existing_id is not None:
                        merged_dups += 1
                        for sk in norm_skills:
                            dup_skill_pairs.append((existing_id, sk))
                        continue

                    if slug in new_rows_by_slug:
                        merged_dups += 1
                        continue
                    new_rows_by_slug[slug] = (row, norm_skills)
                    if u_key:
                        by_url[u_key] = -1  # Reserve inside batch to avoid intra-run dups.
                    if t_key:
                        by_tcl[t_key] = -1

                new_items = list(new_rows_by_slug.values())
                with engine.begin() as conn:
                    raw_conn = conn.connection.driver_connection
                    with raw_conn.cursor() as cur:
                        skill_pairs: list[tuple[int, str]] = [
                            (jid, sk) for jid, sk in dup_skill_pairs if jid > 0
                        ]
                        if new_items:
                            job_tuples = [
                                (
                                    r["source"],
                                    r["source_job_id"],
                                    r["title"],
                                    r["company"],
                                    r["location"],
                                    r["description"],
                                    r["salary_min"],
                                    r["salary_max"],
                                    r["category"],
                                    r["job_type"],
                                    r["posted_at"],
                                    r["url"],
                                )
                                for r, _ in new_items
                            ]
                            returned = execute_values(
                                cur,
                                "INSERT INTO raw_jobs (source, source_job_id, title, company, "
                                "location, description, salary_min, salary_max, category, "
                                "job_type, posted_at, url, fetched_at) VALUES %s "
                                "ON CONFLICT (source, source_job_id) DO UPDATE SET "
                                "title=EXCLUDED.title, company=EXCLUDED.company, "
                                "location=EXCLUDED.location, description=EXCLUDED.description, "
                                "category=EXCLUDED.category, posted_at=EXCLUDED.posted_at, "
                                "url=EXCLUDED.url, fetched_at=NOW() "
                                "RETURNING id, source_job_id, url, title, company, location",
                                [(*t, datetime.now(timezone.utc)) for t in job_tuples],
                                page_size=200,
                                fetch=True,
                            )
                            slug_to_id = {}
                            for jid, slug, url, title, company, loc in returned:
                                slug_to_id[slug] = jid
                                u_k = dedupe_key_url(url)
                                if u_k:
                                    by_url[u_k] = jid
                                t_k = dedupe_key_tcl(title, company, loc)
                                if t_k:
                                    by_tcl[t_k] = jid
                            inserted = len(returned)
                            for r, norm_skills in new_items:
                                jid = slug_to_id.get(r["source_job_id"])
                                if jid:
                                    for sk in norm_skills:
                                        skill_pairs.append((jid, sk))

                        if skill_pairs:
                            execute_values(
                                cur,
                                "INSERT INTO job_skills (job_id, skill) VALUES %s "
                                "ON CONFLICT (job_id, skill) DO NOTHING",
                                list(set(skill_pairs)),
                                page_size=500,
                            )

                _log_run(
                    engine,
                    started_at=started_at,
                    finished_at=datetime.now(timezone.utc),
                    query=f"{cat}:{query}",
                    rows_fetched=fetched,
                    rows_upserted=inserted,
                    status="success",
                )
            except Exception as exc:
                safe_error = f"{type(exc).__name__}: {str(exc)[:300]}"
                try:
                    _log_run(
                        engine,
                        started_at=started_at,
                        finished_at=datetime.now(timezone.utc),
                        query=f"{cat}:{query}",
                        rows_fetched=fetched,
                        rows_upserted=inserted,
                        status="failed",
                        error=safe_error,
                    )
                except Exception:
                    pass
                raise

            total_fetched += fetched
            total_inserted += inserted
            total_merged_dups += merged_dups
            print(
                f"freehire [{cat}] '{query}': fetched {fetched}, "
                f"inserted {inserted}, deduped {merged_dups}"
            )

        print(
            f"freehire done. Total fetched: {total_fetched}, "
            f"inserted: {total_inserted}, deduped: {total_merged_dups}."
        )
        if total_inserted > 0:
            from src.api.cache import bump_cache_version

            if bump_cache_version():
                print("Cache invalidated (global version bumped).")
    finally:
        engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch job postings in India from freehire.me across categories."
    )
    parser.add_argument(
        "--limit-per-category",
        type=int,
        default=100,
        help="Maximum jobs to fetch per category (default: 100).",
    )
    parser.add_argument(
        "--categories",
        type=str,
        default=None,
        help="Comma-separated category names (default: all).",
    )
    args = parser.parse_args()
    selected = (
        [c.strip() for c in args.categories.split(",") if c.strip()]
        if args.categories
        else None
    )
    run_freehire_ingest(
        limit_per_category=max(1, args.limit_per_category),
        selected_categories=selected,
    )


if __name__ == "__main__":
    main()
