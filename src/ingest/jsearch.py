import base64
import time
from typing import Any

import requests

from src.config import JSEARCH_COUNTRY, RAPIDAPI_KEY

BASE_URL = "https://jsearch.p.rapidapi.com/search-v2"
API_HOST = "jsearch.p.rapidapi.com"
RETRY_WAIT_SECONDS = 2
REQUEST_TIMEOUT_SECONDS = 60


def stable_job_id(raw_job_id: Any) -> Any:
    """Extract the stable job prefix from rotating JSearch search-v2 job_ids.

    JSearch v2 encodes job_id as base64('<stable_id>:<per_request_token>:<checksum>').
    Keeping only '<stable_id>' lets Postgres deduplicate the same job across runs.
    Plain non-v2 IDs are returned unchanged.
    """
    if not isinstance(raw_job_id, str) or not raw_job_id.strip():
        return raw_job_id

    padded = raw_job_id + "=" * (-len(raw_job_id) % 4)
    try:
        decoded = base64.urlsafe_b64decode(padded).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return raw_job_id

    if decoded.count(":") >= 2:
        prefix = decoded.split(":", 1)[0].strip()
        if prefix:
            return prefix

    return raw_job_id


def fetch_page(
    query: str,
    num_pages: int = 1,
    date_posted: str = "all",
) -> list[dict[str, Any]]:
    """Fetch job postings from JSearch on RapidAPI with one retry on 429/5xx."""
    if not RAPIDAPI_KEY:
        raise ValueError(
            "RAPIDAPI_KEY is not set. Add it to your .env file before running ingestion."
        )

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": API_HOST,
    }
    params = {
        "query": query,
        "country": JSEARCH_COUNTRY,
        "num_pages": num_pages,
        "date_posted": date_posted,
    }

    for attempt in range(2):
        try:
            response = requests.get(
                BASE_URL,
                headers=headers,
                params=params,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.RequestException:
            if attempt == 0:
                time.sleep(RETRY_WAIT_SECONDS)
                continue
            raise RuntimeError(
                "JSearch API request failed due to a network error after retry."
            ) from None

        status = response.status_code
        if status == 429 or 500 <= status < 600:
            if attempt == 0:
                time.sleep(RETRY_WAIT_SECONDS)
                continue
            raise RuntimeError(
                f"JSearch API request failed with HTTP {status} after retry."
            )

        if status >= 400:
            raise RuntimeError(f"JSearch API request failed with HTTP {status}.")

        payload = response.json()
        api_status = payload.get("status")
        if api_status not in (None, "OK"):
            raise RuntimeError(f"JSearch API returned status: {api_status}")

        data = payload.get("data") or {}
        return list(data.get("jobs") or [])

    raise RuntimeError("JSearch API request failed unexpectedly.")


def normalise(job: dict[str, Any]) -> dict[str, Any]:
    """Map one raw JSearch job dict into a raw_jobs row dict."""
    city = job.get("job_city")
    location = city if city else job.get("job_location")

    return {
        "source": "jsearch",
        "source_job_id": stable_job_id(job.get("job_id")),
        "title": job.get("job_title"),
        "company": job.get("employer_name"),
        "location": location,
        "description": job.get("job_description"),
        "salary_min": job.get("job_min_salary"),
        "salary_max": job.get("job_max_salary"),
        "category": job.get("job_employment_type"),
        "posted_at": job.get("job_posted_at_datetime_utc"),
        "url": job.get("job_apply_link"),
    }
