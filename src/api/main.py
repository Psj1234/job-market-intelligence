from datetime import datetime
from typing import Any

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, Field
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError

from fastapi.security import HTTPAuthorizationCredentials
from src.api.auth import (
    GET_USER_BY_ID_SQL,
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserOut,
    _BEARER_SCHEME,
    _extract_bearer_user_id,
    create_access_token,
    get_current_user,
    get_optional_current_user,
    hash_password,
    verify_password,
)
from src.api import cache
from src.api.database import get_db, normalise_database_url, open_db  # noqa: F401
from src.config import CORS_ORIGIN_REGEX, CORS_ORIGINS
from src.api.matching import (
    APPLIES_PER_CATEGORY_SQL,
    APPLIES_PER_DAY_SQL,
    GET_JOB_DETAIL_SQL,
    GET_JOB_URL_SQL,
    GET_USER_RESUME_BYTES_SQL,
    INSERT_APPLY_CLICK_SQL,
    MATCH_JOBS_SQL_BASE,
    MOST_APPLIED_JOBS_SQL,
    ApplyAnalytics,
    CategoryApplyCount,
    DailyApplyCount,
    JobDetail,
    MatchedJob,
    TopAppliedJob,
    is_safe_http_url,
    rank_jobs,
)
from src.api.resume import (
    ALLOWED_RETENTION_DAYS,
    DELETE_RESUME_SQL,
    DELETE_USER_SKILLS_SQL,
    GET_RESUME_METADATA_SQL,
    GET_USER_SKILLS_SQL,
    INSERT_USER_SKILL_SQL,
    MAX_RESUME_BYTES,
    SCANNED_PDF_MESSAGE,
    UPSERT_RESUME_SQL,
    DeleteResumeResponse,
    ResumeMetadata,
    ResumeUploadResponse,
    UserSkillsResponse,
    extract_pdf_text,
    is_pdf_header,
    is_pdf_upload,
    sanitise_filename,
)
from src.transform.skills import extract_skills

limiter = Limiter(key_func=get_remote_address, default_limits=[])

app = FastAPI(
    title="Job Market Intelligence API",
    description="Search India data-role job postings, top skills by city, and market summary stats.",
    version="0.1.0",
)

app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": "Rate limit exceeded. Please try again in a minute."},
        headers={"Retry-After": "60"},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=CORS_ORIGIN_REGEX,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Cache", "Retry-After"],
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


@app.get("/health")
def health_check(conn: Connection = Depends(get_db)) -> JSONResponse:
    db_status = "ok"
    http_status = status.HTTP_200_OK
    try:
        conn.execute(text("SELECT 1;")).scalar()
    except Exception:
        db_status = "error"
        http_status = status.HTTP_503_SERVICE_UNAVAILABLE

    cache_status = cache.cache_health_status()
    return JSONResponse(
        status_code=http_status,
        content={
            "status": "ok" if db_status == "ok" else "error",
            "database": db_status,
            "cache": cache_status,
        },
    )


@app.get("/search", response_model=list[JobSearchResult])
@limiter.limit("60/minute")
def search_jobs(
    request: Request,
    response: Response,
    q: str = Query(..., min_length=1, description="Keyword to search in title and description."),
    city: str | None = Query(default=None, description="Optional city/location filter."),
    category: str | None = Query(default=None, description="Optional job category filter."),
    location: str | None = Query(default=None, description="Optional location filter."),
    job_type: str | None = Query(default=None, description="Optional employment type filter."),
    limit: int = Query(default=20, ge=1, le=100, description="Max results to return (1-100)."),
) -> Any:
    cache_params = {
        "q": q.strip().lower(),
        "city": (city or "").strip().lower(),
        "category": (category or "").strip().lower(),
        "location": (location or "").strip().lower(),
        "job_type": (job_type or "").strip().lower(),
        "limit": limit,
    }
    cache_key = cache.get_search_cache_key(cache_params)
    hit, cached = cache.get_cached_json(cache_key)
    if hit:
        return JSONResponse(content=cached, headers={"X-Cache": "HIT"})

    params: dict[str, Any] = {"q": f"%{q.strip()}%", "limit": limit}
    clauses: list[str] = []
    if city is not None and city.strip():
        clauses.append("AND rj.location ILIKE :city")
        params["city"] = f"%{city.strip()}%"
    if category is not None and category.strip():
        clauses.append("AND LOWER(rj.category) = LOWER(:category)")
        params["category"] = category.strip()
    if location is not None and location.strip():
        clauses.append("AND rj.location ILIKE :location")
        params["location"] = f"%{location.strip()}%"
    if job_type is not None and job_type.strip():
        clauses.append("AND rj.job_type ILIKE :job_type")
        params["job_type"] = f"%{job_type.strip()}%"

    query = text(SEARCH_SQL_BASE.format(city_clause="\n    ".join(clauses)))
    with open_db(request) as conn:
        rows = conn.execute(query, params).mappings().all()

    results = [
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
    serialised = [item.model_dump(mode="json") for item in results]
    stored = cache.set_cached_json(cache_key, serialised)
    response.headers["X-Cache"] = "MISS" if stored else "BYPASS"
    return results


@app.get("/skills", response_model=list[SkillCount])
@limiter.limit("60/minute")
def get_skills(
    request: Request,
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
@limiter.limit("60/minute")
def get_stats(request: Request, conn: Connection = Depends(get_db)) -> MarketStats:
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


@app.post("/profile/resume", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    retention_days: int = Form(default=10),
    current_user: UserOut = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> ResumeUploadResponse:
    if retention_days not in ALLOWED_RETENTION_DAYS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="retention_days must be 10 or 30.",
        )

    if not is_pdf_upload(file.filename, file.content_type):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are accepted.",
        )

    # Read at most MAX_RESUME_BYTES + 1 byte to enforce the 5 MB limit safely.
    file_bytes = await file.read(MAX_RESUME_BYTES + 1)
    if len(file_bytes) > MAX_RESUME_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Resume PDF exceeds the 5 MB limit.",
        )
    if not is_pdf_header(file_bytes):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid PDF.",
        )

    try:
        pdf_text = extract_pdf_text(file_bytes)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not parse PDF file.",
        )

    matched_skills = sorted(extract_skills(pdf_text))
    file_name = sanitise_filename(file.filename)

    row = conn.execute(
        UPSERT_RESUME_SQL,
        {
            "user_id": current_user.id,
            "file_name": file_name,
            "file_bytes": file_bytes,
            "retention_days": retention_days,
        },
    ).mappings().one()
    conn.execute(DELETE_USER_SKILLS_SQL, {"user_id": current_user.id})
    for skill in matched_skills:
        conn.execute(
            INSERT_USER_SKILL_SQL,
            {"user_id": current_user.id, "skill": skill},
        )
    conn.commit()
    cache.bump_user_cache_version(current_user.id)

    hint = SCANNED_PDF_MESSAGE if not pdf_text.strip() else None
    return ResumeUploadResponse(
        file_name=row["file_name"],
        uploaded_at=row["uploaded_at"],
        expires_at=row["expires_at"],
        skills_count=len(matched_skills),
        retention_days=retention_days,
        message=hint,
    )


@app.get("/profile/resume", response_model=ResumeMetadata)
def get_resume_metadata(
    current_user: UserOut = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> ResumeMetadata:
    row = conn.execute(
        GET_RESUME_METADATA_SQL,
        {"user_id": current_user.id},
    ).mappings().first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume on file. Upload a PDF resume.",
        )

    return ResumeMetadata(
        file_name=row["file_name"],
        uploaded_at=row["uploaded_at"],
        expires_at=row["expires_at"],
        skills_count=int(row["skills_count"]),
    )


@app.delete("/profile/resume", response_model=DeleteResumeResponse)
def delete_resume(
    current_user: UserOut = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> DeleteResumeResponse:
    conn.execute(DELETE_RESUME_SQL, {"user_id": current_user.id})
    conn.execute(DELETE_USER_SKILLS_SQL, {"user_id": current_user.id})
    conn.commit()
    cache.bump_user_cache_version(current_user.id)
    return DeleteResumeResponse(
        message="Resume and extracted skills deleted. Upload a new resume to rebuild your profile."
    )


@app.get("/profile/skills", response_model=UserSkillsResponse)
def get_profile_skills(
    current_user: UserOut = Depends(get_current_user),
    conn: Connection = Depends(get_db),
) -> UserSkillsResponse:
    rows = conn.execute(
        GET_USER_SKILLS_SQL,
        {"user_id": current_user.id},
    ).fetchall()
    return UserSkillsResponse(skills=[row[0] for row in rows])


@app.get("/match", response_model=list[MatchedJob])
def match_jobs(
    request: Request,
    response: Response,
    category: str | None = Query(default=None, description="Optional job category filter."),
    location: str | None = Query(default=None, description="Optional location filter."),
    job_type: str | None = Query(default=None, description="Optional employment type filter."),
    limit: int = Query(default=20, ge=1, le=100, description="Max ranked results (1-100)."),
    credentials: HTTPAuthorizationCredentials | None = Depends(_BEARER_SCHEME),
) -> Any:
    user_override = request.app.dependency_overrides.get(get_current_user)
    if user_override is not None:
        user_id = user_override().id
    else:
        user_id = _extract_bearer_user_id(credentials)

    cache_params = {
        "category": (category or "").strip().lower(),
        "location": (location or "").strip().lower(),
        "job_type": (job_type or "").strip().lower(),
        "limit": limit,
    }
    cache_key = cache.get_match_cache_key(user_id, cache_params)
    hit, cached = cache.get_cached_json(cache_key)
    if hit:
        return JSONResponse(content=cached, headers={"X-Cache": "HIT"})

    filters: list[str] = []
    params: dict[str, Any] = {}
    if category is not None and category.strip():
        filters.append("AND LOWER(rj.category) = LOWER(:category)")
        params["category"] = category.strip()
    if location is not None and location.strip():
        filters.append("AND rj.location ILIKE :location")
        params["location"] = f"%{location.strip()}%"
    if job_type is not None and job_type.strip():
        filters.append("AND rj.job_type ILIKE :job_type")
        params["job_type"] = f"%{job_type.strip()}%"

    query = text(MATCH_JOBS_SQL_BASE.format(filters="\n    ".join(filters)))
    with open_db(request) as conn:
        if user_override is None:
            user_row = conn.execute(GET_USER_BY_ID_SQL, {"user_id": user_id}).mappings().first()
            if user_row is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or missing authentication token.",
                    headers={"WWW-Authenticate": "Bearer"},
                )
        skill_rows = conn.execute(
            GET_USER_SKILLS_SQL,
            {"user_id": user_id},
        ).fetchall()
        user_skills = {row[0] for row in skill_rows}

        resume_row = conn.execute(
            GET_USER_RESUME_BYTES_SQL,
            {"user_id": user_id},
        ).mappings().first()
        resume_text = ""
        if resume_row is not None and resume_row.get("file_bytes"):
            try:
                resume_text = extract_pdf_text(bytes(resume_row["file_bytes"]))
            except ValueError:
                resume_text = ""

        job_rows = [dict(row) for row in conn.execute(query, params).mappings().all()]

    ranked = rank_jobs(user_skills, resume_text, job_rows, limit=limit)
    results = [MatchedJob(**item) for item in ranked]
    serialised = [item.model_dump(mode="json") for item in results]
    stored = cache.set_cached_json(cache_key, serialised)
    response.headers["X-Cache"] = "MISS" if stored else "BYPASS"
    return results


@app.get("/jobs/{job_id}", response_model=JobDetail)
@limiter.limit("60/minute")
def get_job_detail(
    request: Request,
    job_id: int,
    conn: Connection = Depends(get_db),
) -> JobDetail:
    row = conn.execute(GET_JOB_DETAIL_SQL, {"job_id": job_id}).mappings().first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return JobDetail(
        job_id=int(row["job_id"]),
        title=row["title"],
        company=row["company"],
        location=row["location"],
        description=row["description"],
        salary_min=float(row["salary_min"]) if row["salary_min"] is not None else None,
        salary_max=float(row["salary_max"]) if row["salary_max"] is not None else None,
        category=row["category"],
        job_type=row["job_type"],
        posted_at=row["posted_at"],
        url=row["url"],
        skills=sorted(list(row["skills"] or [])),
    )


@app.get("/go/{job_id}")
def track_apply_redirect(
    job_id: int,
    current_user: UserOut | None = Depends(get_optional_current_user),
    conn: Connection = Depends(get_db),
) -> RedirectResponse:
    row = conn.execute(GET_JOB_URL_SQL, {"job_id": job_id}).mappings().first()
    if row is None or not is_safe_http_url(row["url"]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job apply link not found.",
        )

    conn.execute(
        INSERT_APPLY_CLICK_SQL,
        {
            "job_id": job_id,
            "user_id": current_user.id if current_user is not None else None,
        },
    )
    conn.commit()
    return RedirectResponse(url=row["url"], status_code=status.HTTP_302_FOUND)


@app.get("/analytics/applies", response_model=ApplyAnalytics)
@limiter.limit("60/minute")
def get_apply_analytics(request: Request, conn: Connection = Depends(get_db)) -> ApplyAnalytics:
    top_rows = conn.execute(MOST_APPLIED_JOBS_SQL).mappings().all()
    cat_rows = conn.execute(APPLIES_PER_CATEGORY_SQL).mappings().all()
    day_rows = conn.execute(APPLIES_PER_DAY_SQL).mappings().all()

    return ApplyAnalytics(
        most_applied_jobs=[
            TopAppliedJob(
                job_id=int(r["job_id"]),
                title=r["title"],
                company=r["company"],
                category=r["category"],
                clicks=int(r["clicks"]),
            )
            for r in top_rows
        ],
        applies_per_category=[
            CategoryApplyCount(category=r["category"], clicks=int(r["clicks"]))
            for r in cat_rows
        ],
        applies_per_day=[
            DailyApplyCount(day=r["day"], clicks=int(r["clicks"]))
            for r in day_rows
        ],
    )
