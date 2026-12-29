from collections import Counter
from datetime import datetime
import math
import re
from typing import Any
from urllib.parse import urlparse

from pydantic import BaseModel, Field
from sqlalchemy import text

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "in", "is", "it", "of", "on", "or", "that", "the", "to", "with",
        "will", "you", "your", "we", "our", "this", "have", "has", "experience",
        "role", "team", "work", "skills", "required",
    }
)

SKILL_WEIGHT = 0.70
TEXT_WEIGHT = 0.30

GET_USER_RESUME_BYTES_SQL = text(
    """
    SELECT file_bytes
    FROM resumes
    WHERE user_id = :user_id
      AND expires_at >= NOW();
    """
)

MATCH_JOBS_SQL_BASE = """
    SELECT
        rj.id AS job_id,
        rj.title,
        rj.company,
        rj.location,
        rj.category,
        rj.job_type,
        rj.posted_at,
        rj.description,
        rj.url,
        COALESCE(
            ARRAY_AGG(js.skill ORDER BY js.skill) FILTER (WHERE js.skill IS NOT NULL),
            '{{}}'
        ) AS skills
    FROM raw_jobs rj
    LEFT JOIN job_skills js ON js.job_id = rj.id
    WHERE 1=1
    {filters}
    GROUP BY rj.id;
"""

GET_JOB_DETAIL_SQL = text(
    """
    SELECT
        rj.id AS job_id,
        rj.title,
        rj.company,
        rj.location,
        rj.description,
        rj.salary_min,
        rj.salary_max,
        rj.category,
        rj.job_type,
        rj.posted_at,
        rj.url,
        COALESCE(
            ARRAY_AGG(js.skill ORDER BY js.skill) FILTER (WHERE js.skill IS NOT NULL),
            '{}'
        ) AS skills
    FROM raw_jobs rj
    LEFT JOIN job_skills js ON js.job_id = rj.id
    WHERE rj.id = :job_id
    GROUP BY rj.id;
    """
)

GET_JOB_URL_SQL = text(
    """
    SELECT id, url
    FROM raw_jobs
    WHERE id = :job_id;
    """
)

INSERT_APPLY_CLICK_SQL = text(
    """
    INSERT INTO apply_clicks (job_id, user_id)
    VALUES (:job_id, :user_id);
    """
)

MOST_APPLIED_JOBS_SQL = text(
    """
    SELECT
        rj.id AS job_id,
        rj.title,
        rj.company,
        rj.category,
        COUNT(*)::int AS clicks
    FROM apply_clicks ac
    JOIN raw_jobs rj ON rj.id = ac.job_id
    GROUP BY rj.id, rj.title, rj.company, rj.category
    ORDER BY clicks DESC, rj.id DESC
    LIMIT 20;
    """
)

APPLIES_PER_CATEGORY_SQL = text(
    """
    SELECT
        COALESCE(rj.category, 'uncategorised') AS category,
        COUNT(*)::int AS clicks
    FROM apply_clicks ac
    JOIN raw_jobs rj ON rj.id = ac.job_id
    GROUP BY 1
    ORDER BY clicks DESC, category ASC;
    """
)

APPLIES_PER_DAY_SQL = text(
    """
    SELECT
        TO_CHAR(DATE_TRUNC('day', ac.clicked_at AT TIME ZONE 'UTC'), 'YYYY-MM-DD') AS day,
        COUNT(*)::int AS clicks
    FROM apply_clicks ac
    GROUP BY 1
    ORDER BY day ASC;
    """
)


class MatchedJob(BaseModel):
    job_id: int
    title: str | None = None
    company: str | None = None
    location: str | None = None
    category: str | None = None
    job_type: str | None = None
    posted_at: datetime | None = None
    match_pct: float
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    apply_url: str


class JobDetail(BaseModel):
    job_id: int
    title: str | None = None
    company: str | None = None
    location: str | None = None
    description: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    category: str | None = None
    job_type: str | None = None
    posted_at: datetime | None = None
    url: str | None = None
    skills: list[str] = Field(default_factory=list)


class TopAppliedJob(BaseModel):
    job_id: int
    title: str | None = None
    company: str | None = None
    category: str | None = None
    clicks: int


class CategoryApplyCount(BaseModel):
    category: str
    clicks: int


class DailyApplyCount(BaseModel):
    day: str
    clicks: int


class ApplyAnalytics(BaseModel):
    most_applied_jobs: list[TopAppliedJob]
    applies_per_category: list[CategoryApplyCount]
    applies_per_day: list[DailyApplyCount]


def is_safe_http_url(url: str | None) -> bool:
    """Allow redirects only to http:// or https:// URLs with a host."""
    if not url or not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() in ("http", "https") and bool(parsed.netloc)


def _tokenise(text_value: str | None) -> list[str]:
    if not text_value:
        return []
    return [tok for tok in _TOKEN_RE.findall(text_value.lower()) if tok not in _STOPWORDS]


def compute_tfidf_similarities(
    query_text: str,
    documents: list[str],
) -> list[float]:
    """Compute pure-Python TF-IDF cosine similarity between query_text and each doc."""
    if not documents:
        return []
    query_tokens = _tokenise(query_text)
    if not query_tokens:
        return [0.0 for _ in documents]

    doc_tokens = [_tokenise(doc) for doc in documents]
    corpus_size = len(doc_tokens) + 1  # Include query doc for smoothed IDF.

    df: Counter[str] = Counter()
    for tokens in [query_tokens, *doc_tokens]:
        for term in set(tokens):
            df[term] += 1

    idf = {term: math.log((1 + corpus_size) / (1 + count)) + 1.0 for term, count in df.items()}

    def _tfidf_vector(tokens: list[str]) -> tuple[dict[str, float], float]:
        counts = Counter(tokens)
        vec = {term: (count / len(tokens)) * idf[term] for term, count in counts.items()}
        norm = math.sqrt(sum(val * val for val in vec.values()))
        return vec, norm

    q_vec, q_norm = _tfidf_vector(query_tokens)
    if q_norm == 0.0:
        return [0.0 for _ in documents]

    scores: list[float] = []
    for tokens in doc_tokens:
        if not tokens:
            scores.append(0.0)
            continue
        d_vec, d_norm = _tfidf_vector(tokens)
        if d_norm == 0.0:
            scores.append(0.0)
            continue
        dot = sum(val * d_vec.get(term, 0.0) for term, val in q_vec.items())
        cosine = dot / (q_norm * d_norm)
        scores.append(max(0.0, min(1.0, cosine)))
    return scores


def score_job_match(
    user_skills: set[str],
    job_skills: set[str],
    text_similarity: float,
) -> dict[str, Any]:
    """Combine skill overlap and TF-IDF similarity into a 0-100 match percentage."""
    norm_user = {s.strip().lower() for s in user_skills if s and s.strip()}
    norm_job = {s.strip().lower() for s in job_skills if s and s.strip()}

    matched = sorted(norm_user & norm_job)
    missing = sorted(norm_job - norm_user)
    sim = max(0.0, min(1.0, float(text_similarity)))

    if norm_job:
        skill_overlap = len(matched) / len(norm_job)
        raw_score = SKILL_WEIGHT * skill_overlap + TEXT_WEIGHT * sim
    else:
        raw_score = sim

    return {
        "match_pct": round(raw_score * 100.0, 1),
        "matched_skills": matched,
        "missing_skills": missing,
    }


def rank_jobs(
    user_skills: set[str],
    resume_text: str,
    jobs: list[dict[str, Any]],
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Rank candidate jobs descending by match_pct and return the top `limit`."""
    if not jobs:
        return []

    query_text = (resume_text or "").strip() or " ".join(sorted(user_skills))
    documents = [
        f"{job.get('title') or ''} {job.get('description') or ''} {' '.join(job.get('skills') or [])}"
        for job in jobs
    ]
    similarities = compute_tfidf_similarities(query_text, documents)

    ranked: list[dict[str, Any]] = []
    for job, sim in zip(jobs, similarities):
        job_skills = set(job.get("skills") or [])
        scored = score_job_match(user_skills, job_skills, sim)
        job_id = int(job["job_id"])
        ranked.append(
            {
                "job_id": job_id,
                "title": job.get("title"),
                "company": job.get("company"),
                "location": job.get("location"),
                "category": job.get("category"),
                "job_type": job.get("job_type"),
                "posted_at": job.get("posted_at"),
                "match_pct": scored["match_pct"],
                "matched_skills": scored["matched_skills"],
                "missing_skills": scored["missing_skills"],
                "apply_url": f"/go/{job_id}",
            }
        )

    ranked.sort(key=lambda item: (-item["match_pct"], -item["job_id"]))
    return ranked[:limit]
