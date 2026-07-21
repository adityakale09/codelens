"""
CodeLens - API Dependencies
FastAPI dependency injection for database sessions and authentication.
"""

from typing import Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, UserNotFoundError
from app.core.security import decode_access_token_safe
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import TokenData

# ---------------------------------------------------------------------------
# Security scheme
# ---------------------------------------------------------------------------
# HTTPBearer auto-extracts Bearer tokens from Authorization header
# and returns 403 if header is malformed.
security_scheme = HTTPBearer(auto_error=False)


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
# get_db is already defined in app.core.database and imported here
# for convenience so routes only need: from app.api.deps import get_db


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Validate JWT and return the authenticated User instance.

    Args:
        credentials: Bearer token from Authorization header.
        db: Async database session.

    Returns:
        Authenticated User ORM instance.

    Raises:
        HTTPException(401): If token is missing, invalid, or expired.
        HTTPException(404): If token is valid but user no longer exists.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token_safe(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = UUID(payload.sub)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token payload.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User associated with token not found.",
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Ensure the authenticated user account is active.

    Args:
        current_user: User from get_current_user dependency.

    Returns:
        Active User instance.

    Raises:
        HTTPException(403): If account is deactivated.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Ensure the authenticated user has superuser privileges.

    Args:
        current_user: Active user from get_current_active_user.

    Returns:
        Superuser instance.

    Raises:
        HTTPException(403): If user lacks admin rights.
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required.",
        )
    return current_user
