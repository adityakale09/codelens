"""
CodeLens - Security Utilities
Password hashing, JWT creation, and token verification.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

# ---------------------------------------------------------------------------
# Password Hashing
# ---------------------------------------------------------------------------
# CryptContext allows algorithm upgrades over time without breaking
# existing hashes. pbkdf2_sha256 avoids the bcrypt backend issues seen
# in the current local environment while remaining secure for MVP.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a bcrypt hash.

    Args:
        plain_password: Raw password from user input.
        hashed_password: Stored bcrypt hash from database.

    Returns:
        True if password matches, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a plain password using bcrypt.

    Args:
        password: Raw password (should be validated for strength upstream).

    Returns:
        Bcrypt hash string safe for database storage.
    """
    return pwd_context.hash(password)


# ---------------------------------------------------------------------------
# JWT
# ---------------------------------------------------------------------------
class TokenPayload(BaseModel):
    """Structured representation of a decoded JWT payload.

    Using a Pydantic model gives us validation and IDE autocomplete
    instead of raw dictionary access.
    """
    sub: str          # Subject (user id)
    exp: datetime     # Expiration time
    iat: datetime     # Issued at
    type: str         # "access" or "refresh"


def create_access_token(
    subject: str,
    expires_delta: Optional[timedelta] = None,
    token_type: str = "access",
) -> str:
    """Generate a JWT access token.

    Args:
        subject: Unique identifier (typically user UUID).
        expires_delta: Custom expiry duration. Defaults to settings value.
        token_type: "access" or "refresh" for future token rotation.

    Returns:
        Encoded JWT string.
    """
    now = datetime.now(timezone.utc)

    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": now,
        "type": token_type,
    }

    encoded = jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    return encoded


def decode_access_token(token: str) -> TokenPayload:
    """Decode and validate a JWT access token.

    Args:
        token: JWT string from Authorization header.

    Returns:
        Validated TokenPayload.

    Raises:
        jwt.ExpiredSignatureError: Token has expired.
        jwt.InvalidTokenError: Token is malformed or signature invalid.
    """
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
    )
    return TokenPayload(**payload)


def decode_access_token_safe(token: str) -> Optional[TokenPayload]:
    """Safely decode a JWT without raising exceptions.

    Use this when you want to attempt auth but not fail the request
    (e.g., optional authentication endpoints).

    Args:
        token: JWT string from Authorization header.

    Returns:
        TokenPayload if valid, None otherwise.
    """
    try:
        return decode_access_token(token)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None
