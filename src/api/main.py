from datetime import datetime
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError

from src.api.auth import (
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserOut,
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from src.api.database import get_db, normalise_database_url  # noqa: F401

app = FastAPI(
    title="Job Market Intelligence API",
    description="Search India data-role job postings, top skills by city, and market summary stats.",
    version="0.1.0",
)


class JobSearchResult(BaseModel):
    job_id: int
    title: str | None = None
    company: str | None = None
    city: str | None = None
    url: str | None = None
    posted_at: datetime | None = None
    skills: list[str] = Field(default_factory=list)


class SkillCount(BaseModel):
    skill: str
    postings: int


class MarketStats(BaseModel):
    total_postings: int
    distinct_companies: int
    earliest_posted_at: datetime | None = None
    latest_posted_at: datetime | None = None
    last_ingest_at: datetime | None = None


INSERT_USER_SQL = text(
    """
    INSERT INTO users (email, password_hash)
    VALUES (:email, :password_hash)
    RETURNING id, email, created_at;
    """
)

GET_USER_BY_EMAIL_SQL = text(
    """
    SELECT id, email, password_hash, created_at
    FROM users
    WHERE email = :email;
    """
)


SEARCH_SQL_BASE = """
    SELECT
        rj.id AS job_id,
        rj.title,
        rj.company,
        rj.location AS city,
        rj.url,
        rj.posted_at,
        COALESCE(
            ARRAY_AGG(js.skill ORDER BY js.skill) FILTER (WHERE js.skill IS NOT NULL),
            '{{}}'
        ) AS skills
    FROM raw_jobs rj
    LEFT JOIN job_skills js ON js.job_id = rj.id
    WHERE (rj.title ILIKE :q OR rj.description ILIKE :q)
    {city_clause}
    GROUP BY rj.id
    ORDER BY rj.posted_at DESC NULLS LAST, rj.id DESC
    LIMIT :limit;
"""

SKILLS_BY_CITY_SQL = text(
    """
    SELECT skill, postings
    FROM v_top_skills_by_city
    WHERE LOWER(city) = LOWER(:city)
    ORDER BY postings DESC, skill ASC;
    """
)

SKILLS_ALL_SQL = text(
    """
    SELECT skill, SUM(postings)::int AS postings
    FROM v_top_skills_by_city
    GROUP BY skill
    ORDER BY postings DESC, skill ASC;
    """
)

STATS_SQL = text(
    """
    SELECT
        COUNT(*) AS total_postings,
        COUNT(DISTINCT company) AS distinct_companies,
        MIN(posted_at) AS earliest_posted_at,
        MAX(posted_at) AS latest_posted_at,
        MAX(fetched_at) AS last_ingest_at
    FROM raw_jobs;
    """
)


@app.get("/search", response_model=list[JobSearchResult])
def search_jobs(
    q: str = Query(..., min_length=1, description="Keyword to search in title and description."),
    city: str | None = Query(default=None, description="Optional city/location filter."),
    limit: int = Query(default=20, ge=1, le=100, description="Max results to return (1-100)."),
    conn: Connection = Depends(get_db),
) -> list[JobSearchResult]:
    params: dict[str, Any] = {"q": f"%{q.strip()}%", "limit": limit}
    city_clause = ""
    if city is not None and city.strip():
        city_clause = "AND rj.location ILIKE :city"
        params["city"] = f"%{city.strip()}%"

    query = text(SEARCH_SQL_BASE.format(city_clause=city_clause))
    rows = conn.execute(query, params).mappings().all()

    return [
        JobSearchResult(
            job_id=row["job_id"],
            title=row["title"],
            company=row["company"],
            city=row["city"],
            url=row["url"],
            posted_at=row["posted_at"],
            skills=sorted(list(row["skills"] or [])),
        )
        for row in rows
    ]


@app.get("/skills", response_model=list[SkillCount])
def get_skills(
    city: str | None = Query(default=None, description="Optional city filter."),
    conn: Connection = Depends(get_db),
) -> list[SkillCount]:
    if city is not None and city.strip():
        rows = conn.execute(SKILLS_BY_CITY_SQL, {"city": city.strip()}).mappings().all()
    else:
        rows = conn.execute(SKILLS_ALL_SQL).mappings().all()

    return [
        SkillCount(skill=row["skill"], postings=int(row["postings"]))
        for row in rows
    ]


@app.get("/stats", response_model=MarketStats)
def get_stats(conn: Connection = Depends(get_db)) -> MarketStats:
    row = conn.execute(STATS_SQL).mappings().one()
    return MarketStats(
        total_postings=int(row["total_postings"]),
        distinct_companies=int(row["distinct_companies"]),
        earliest_posted_at=row["earliest_posted_at"],
        latest_posted_at=row["latest_posted_at"],
        last_ingest_at=row["last_ingest_at"],
    )


@app.post("/auth/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, conn: Connection = Depends(get_db)) -> UserOut:
    pw_hash = hash_password(payload.password)
    try:
        row = conn.execute(
            INSERT_USER_SQL,
            {"email": payload.email, "password_hash": pw_hash},
        ).mappings().one()
        conn.commit()
    except IntegrityError:
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered.",
        )

    return UserOut(
        id=int(row["id"]),
        email=row["email"],
        created_at=row["created_at"],
    )


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, conn: Connection = Depends(get_db)) -> TokenResponse:
    row = conn.execute(GET_USER_BY_EMAIL_SQL, {"email": payload.email}).mappings().first()
    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(user_id=int(row["id"]))
    return TokenResponse(access_token=token, token_type="bearer")


@app.get("/auth/me", response_model=UserOut)
def auth_me(current_user: UserOut = Depends(get_current_user)) -> UserOut:
    return current_user
