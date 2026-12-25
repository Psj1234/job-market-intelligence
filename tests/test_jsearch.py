from unittest.mock import MagicMock

import pytest

from src.ingest import jsearch


FAKE_JOB = {
    "job_id": "abc123",
    "job_title": "Data Analyst",
    "employer_name": "Acme Analytics",
    "job_city": "Bengaluru",
    "job_location": "Bengaluru, Karnataka, India",
    "job_description": "SQL, Python, and Power BI required.",
    "job_min_salary": 800000,
    "job_max_salary": 1200000,
    "job_employment_type": "FULLTIME",
    "job_posted_at_datetime_utc": "2026-12-20T10:15:00.000Z",
    "job_apply_link": "https://example.com/jobs/abc123",
}


def test_normalise_maps_all_fields():
    row = jsearch.normalise(FAKE_JOB)
    assert row == {
        "source": "jsearch",
        "source_job_id": "abc123",
        "title": "Data Analyst",
        "company": "Acme Analytics",
        "location": "Bengaluru",
        "description": "SQL, Python, and Power BI required.",
        "salary_min": 800000,
        "salary_max": 1200000,
        "category": "FULLTIME",
        "posted_at": "2026-12-20T10:15:00.000Z",
        "url": "https://example.com/jobs/abc123",
    }


def test_normalise_falls_back_to_job_location_when_city_missing():
    job = dict(FAKE_JOB, job_city=None, job_location="Mumbai, India")
    row = jsearch.normalise(job)
    assert row["location"] == "Mumbai, India"

    job_blank_city = dict(FAKE_JOB, job_city="", job_location="Hyderabad, India")
    row_blank = jsearch.normalise(job_blank_city)
    assert row_blank["location"] == "Hyderabad, India"


def test_fetch_page_raises_without_api_key(monkeypatch):
    monkeypatch.setattr(jsearch, "RAPIDAPI_KEY", None)
    mock_get = MagicMock()
    monkeypatch.setattr(jsearch.requests, "get", mock_get)

    with pytest.raises(ValueError, match="RAPIDAPI_KEY"):
        jsearch.fetch_page("data analyst jobs in India", num_pages=1)

    mock_get.assert_not_called()


def test_fetch_page_retries_once_on_429_and_succeeds(monkeypatch):
    monkeypatch.setattr(jsearch, "RAPIDAPI_KEY", "test-secret-key-12345")
    monkeypatch.setattr(jsearch, "JSEARCH_COUNTRY", "in")

    resp_429 = MagicMock(status_code=429)
    resp_ok = MagicMock(status_code=200)
    resp_ok.json.return_value = {"status": "OK", "data": {"jobs": [FAKE_JOB], "cursor": "next"}}

    mock_get = MagicMock(side_effect=[resp_429, resp_ok])
    mock_sleep = MagicMock()
    monkeypatch.setattr(jsearch.requests, "get", mock_get)
    monkeypatch.setattr(jsearch.time, "sleep", mock_sleep)

    jobs = jsearch.fetch_page("data analyst jobs in India", num_pages=2)

    assert len(jobs) == 1
    assert jobs[0]["job_id"] == "abc123"
    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(jsearch.RETRY_WAIT_SECONDS)
    call_kwargs = mock_get.call_args.kwargs
    assert call_kwargs["params"] == {
        "query": "data analyst jobs in India",
        "country": "in",
        "num_pages": 2,
        "date_posted": "all",
    }
    assert call_kwargs["headers"]["X-RapidAPI-Host"] == "jsearch.p.rapidapi.com"


def test_fetch_page_raises_clear_error_after_5xx_without_leaking_key(monkeypatch):
    fake_secret = "super-secret-value-99999"
    monkeypatch.setattr(jsearch, "RAPIDAPI_KEY", fake_secret)

    resp_503 = MagicMock(status_code=503)
    mock_get = MagicMock(side_effect=[resp_503, resp_503])
    mock_sleep = MagicMock()
    monkeypatch.setattr(jsearch.requests, "get", mock_get)
    monkeypatch.setattr(jsearch.time, "sleep", mock_sleep)

    with pytest.raises(RuntimeError) as exc_info:
        jsearch.fetch_page("data scientist jobs in India", num_pages=1)

    message = str(exc_info.value)
    assert "503" in message
    assert fake_secret not in message
    assert "X-RapidAPI-Key" not in message
    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(jsearch.RETRY_WAIT_SECONDS)


def test_normalise_extracts_stable_id_from_rotating_jsearch_v2_job_id():
    import base64

    id_run_1 = base64.urlsafe_b64encode(
        b"MKYt4-Hlp6f8faCTAAAAAA==:tokenOneAAA:10e183b1"
    ).decode("ascii").rstrip("=")
    id_run_2 = base64.urlsafe_b64encode(
        b"MKYt4-Hlp6f8faCTAAAAAA==:tokenTwoBBB:10e183b1"
    ).decode("ascii").rstrip("=")

    row_1 = jsearch.normalise(dict(FAKE_JOB, job_id=id_run_1))
    row_2 = jsearch.normalise(dict(FAKE_JOB, job_id=id_run_2))

    assert row_1["source_job_id"] == "MKYt4-Hlp6f8faCTAAAAAA=="
    assert row_1["source_job_id"] == row_2["source_job_id"]

