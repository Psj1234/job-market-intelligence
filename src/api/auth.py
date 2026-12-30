from datetime import datetime, timedelta, timezone
import re
from typing import Any

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.api.database import get_db
from src.config import JWT_SECRET

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_BEARER_SCHEME = HTTPBearer(auto_error=False)

GET_USER_BY_ID_SQL = text(
    """
    SELECT id, email, created_at
    FROM users
    WHERE id = :user_id;
    """
)


def normalise_email(raw: str) -> str:
    """Trim whitespace, lowercase, and validate a basic email format."""
    cleaned = raw.strip().lower()
    if not _EMAIL_RE.match(cleaned):
        raise ValueError("Invalid email address.")
    return cleaned


class SignupRequest(BaseModel):
    email: str
    password: str = Field(..., min_length=8)

    @field_validator("email")
    @classmethod
    def _validate_email(cls, value: str) -> str:
        return normalise_email(value)


class LoginRequest(BaseModel):
    email: str
    password: str = Field(..., min_length=1)

    @field_validator("email")
    @classmethod
    def _validate_email(cls, value: str) -> str:
        return normalise_email(value)


class UserOut(BaseModel):
    id: int
    email: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def _require_jwt_secret() -> str:
    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET must be set in .env")
    return JWT_SECRET


def hash_password(password: str) -> str:
    """Hash a plain-text password using bcrypt with a random salt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Check a plain-text password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except ValueError:
        return False


def create_access_token(user_id: int) -> str:
    """Issue a signed HS256 JWT expiring 24 hours from now."""
    secret = _require_jwt_secret()
    now = datetime.now(timezone.utc)
    iat = int(now.timestamp())
    exp = int((now + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)).timestamp())
    payload = {
        "sub": str(user_id),
        "iat": iat,
        "exp": exp,
    }
    return jwt.encode(payload, secret, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate an HS256 JWT, returning its claims."""
    secret = _require_jwt_secret()
    return jwt.decode(token, secret, algorithms=[JWT_ALGORITHM])


def _extract_bearer_user_id(credentials: HTTPAuthorizationCredentials | None) -> int:
    """Validate Authorization: Bearer JWT locally (no DB call) and return user_id."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise unauthorized
    try:
        payload = decode_access_token(credentials.credentials)
        sub = payload.get("sub")
        user_id = int(sub) if sub is not None else None
    except (jwt.PyJWTError, ValueError, TypeError):
        raise unauthorized
    if user_id is None:
        raise unauthorized
    return user_id


def get_bearer_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_BEARER_SCHEME),
) -> int:
    """FastAPI dependency returning user_id from the JWT without opening a DB connection."""
    return _extract_bearer_user_id(credentials)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_BEARER_SCHEME),
    conn: Connection = Depends(get_db),
) -> UserOut:
    """Validate Authorization: Bearer JWT and return the matching user."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = _extract_bearer_user_id(credentials)

    row = conn.execute(GET_USER_BY_ID_SQL, {"user_id": user_id}).mappings().first()
    if row is None:
        raise unauthorized

    return UserOut(
        id=int(row["id"]),
        email=row["email"],
        created_at=row["created_at"],
    )


def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_BEARER_SCHEME),
    conn: Connection = Depends(get_db),
) -> UserOut | None:
    """Return the signed-in user when a valid Bearer token is present, else None."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        sub = payload.get("sub")
        user_id = int(sub) if sub is not None else None
    except (jwt.PyJWTError, RuntimeError, ValueError, TypeError):
        return None
    if user_id is None:
        return None
    row = conn.execute(GET_USER_BY_ID_SQL, {"user_id": user_id}).mappings().first()
    if row is None:
        return None
    return UserOut(
        id=int(row["id"]),
        email=row["email"],
        created_at=row["created_at"],
    )
