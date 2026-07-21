"""
CodeLens - Auth API Routes
Authentication endpoints: registration, login, and current user profile.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.core.exceptions import (
    AuthenticationError,
    DuplicateEmailError,
    UserNotFoundError,
)
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import Token, UserCreate, UserLogin, UserResponse
from app.services.user import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_user_service(db: AsyncSession) -> UserService:
    """Factory to build a UserService with injected repository."""
    return UserService(UserRepository(db))


# ---------------------------------------------------------------------------
# POST /auth/register
# ---------------------------------------------------------------------------
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new CodeLens account with email and password.",
)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Register a new user account.

    - **email**: Valid email address (unique).
    - **password**: Minimum 8 characters.
    - **full_name**: Optional display name.
    """
    service = _get_user_service(db)
    try:
        return await service.register(user_in)
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


# ---------------------------------------------------------------------------
# POST /auth/login
# ---------------------------------------------------------------------------
@router.post(
    "/login",
    response_model=Token,
    summary="User login",
    description="Authenticate with email and password to receive a JWT.",
)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Authenticate and receive JWT access token.

    - **email**: Registered email address.
    - **password**: Account password.

    Returns a Bearer token valid for 7 days (MVP default).
    """
    service = _get_user_service(db)
    try:
        return await service.authenticate(
            email=credentials.email,
            password=credentials.password,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        )


# ---------------------------------------------------------------------------
# GET /auth/me
# ---------------------------------------------------------------------------
@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Retrieve the profile of the currently authenticated user.",
)
async def get_me(
    current_user: User = Depends(get_current_active_user),
) -> UserResponse:
    """Return the authenticated user\'s public profile.

    Requires a valid Bearer token in the Authorization header.
    """
    return UserResponse.model_validate(current_user)
