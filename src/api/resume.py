from datetime import datetime
import io
from pathlib import Path

from pydantic import BaseModel
from pypdf import PdfReader
from pypdf.errors import PyPdfError
from sqlalchemy import text

MAX_RESUME_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_RETENTION_DAYS = (10, 30)
PDF_MAGIC_BYTES = b"%PDF-"
SCANNED_PDF_MESSAGE = "No text found — it may be a scanned PDF."

UPSERT_RESUME_SQL = text(
    """
    INSERT INTO resumes (user_id, file_name, file_bytes, uploaded_at, expires_at)
    VALUES (
        :user_id,
        :file_name,
        :file_bytes,
        NOW(),
        NOW() + make_interval(days => :retention_days)
    )
    ON CONFLICT (user_id) DO UPDATE SET
        file_name = EXCLUDED.file_name,
        file_bytes = EXCLUDED.file_bytes,
        uploaded_at = NOW(),
        expires_at = NOW() + make_interval(days => :retention_days)
    RETURNING file_name, uploaded_at, expires_at;
    """
)

DELETE_USER_SKILLS_SQL = text(
    """
    DELETE FROM user_skills
    WHERE user_id = :user_id;
    """
)

INSERT_USER_SKILL_SQL = text(
    """
    INSERT INTO user_skills (user_id, skill)
    VALUES (:user_id, :skill)
    ON CONFLICT (user_id, skill) DO NOTHING;
    """
)

GET_RESUME_METADATA_SQL = text(
    """
    SELECT
        r.file_name,
        r.uploaded_at,
        r.expires_at,
        (
            SELECT COUNT(*)::int
            FROM user_skills us
            WHERE us.user_id = r.user_id
        ) AS skills_count
    FROM resumes r
    WHERE r.user_id = :user_id;
    """
)

DELETE_RESUME_SQL = text(
    """
    DELETE FROM resumes
    WHERE user_id = :user_id;
    """
)

GET_USER_SKILLS_SQL = text(
    """
    SELECT skill
    FROM user_skills
    WHERE user_id = :user_id
    ORDER BY skill ASC;
    """
)


class ResumeMetadata(BaseModel):
    file_name: str
    uploaded_at: datetime
    expires_at: datetime
    skills_count: int


class ResumeUploadResponse(ResumeMetadata):
    retention_days: int
    message: str | None = None


class DeleteResumeResponse(BaseModel):
    message: str


class UserSkillsResponse(BaseModel):
    skills: list[str]


def sanitise_filename(filename: str | None) -> str:
    """Keep only the base filename, defaulting safely if blank."""
    base = Path(filename or "resume.pdf").name.strip()
    return base or "resume.pdf"


def is_pdf_header(file_bytes: bytes) -> bool:
    """Check the standard %PDF- file signature."""
    return file_bytes.startswith(PDF_MAGIC_BYTES)


def is_pdf_upload(filename: str | None, content_type: str | None) -> bool:
    """Accept uploads marked as PDF by extension or MIME type."""
    has_ext = bool(filename and filename.lower().endswith(".pdf"))
    has_mime = bool(content_type and content_type.lower() == "application/pdf")
    return has_ext or has_mime


def extract_pdf_text(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pypdf without logging its content."""
    if not is_pdf_header(file_bytes):
        raise ValueError("Uploaded file is not a valid PDF.")
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    except (PyPdfError, OSError, ValueError, TypeError):
        raise ValueError("Could not parse PDF file.") from None
