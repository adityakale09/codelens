"""
CodeLens - Users API Routes
User management endpoints for profile updates and admin operations.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_current_active_user,
    get_current_superuser,
    get_db,
)
from app.core.exceptions import (
    DuplicateEmailError,
    UserNotFoundError,
)
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserResponse, UserUpdate
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["Users"])


def _get_user_service(db: AsyncSession) -> UserService:
    """Factory to build a UserService with injected repository."""
    return UserService(UserRepository(db))


# ---------------------------------------------------------------------------
# GET /users (admin only)
# ---------------------------------------------------------------------------
@router.get(
    "",
    response_model=List[UserResponse],
    summary="List all users",
    description="Admin-only endpoint to list registered users.",
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_superuser),
) -> List[UserResponse]:
    """List users with pagination.

    - **skip**: Number of records to skip.
    - **limit**: Maximum records to return (max 100).
    """
    service = _get_user_service(db)
    users = await service._repo.list_users(skip=skip, limit=limit)
    return [UserResponse.model_validate(u) for u in users]


# ---------------------------------------------------------------------------
# GET /users/{user_id}
# ---------------------------------------------------------------------------
@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve any user\'s profile (admin) or own profile.",
)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> UserResponse:
    """Fetch a user profile by ID.

    Regular users may only access their own profile.
    """
    # Enforce self-access unless admin
    if user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own profile.",
        )

    service = _get_user_service(db)
    try:
        return await service.get_user(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ---------------------------------------------------------------------------
# PUT /users/{user_id}
# ---------------------------------------------------------------------------
@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user profile",
    description="Update profile fields. Users may only update themselves.",
)
async def update_user(
    user_id: UUID,
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> UserResponse:
    """Update user profile.

    - **email**: Must be unique if changed.
    - **full_name**: New display name.
    - **password**: New password (min 8 chars).
    """
    if user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile.",
        )

    service = _get_user_service(db)
    try:
        return await service.update_profile(user_id, update_data)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


# ---------------------------------------------------------------------------
# DELETE /users/{user_id}
# ---------------------------------------------------------------------------
@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate user account",
    description="Soft-delete a user account. Users may only delete themselves.",
)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Deactivate a user account (soft delete).

    Sets `is_active=False`. Data is preserved for potential reactivation.
    """
    if user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only deactivate your own account.",
        )

    service = _get_user_service(db)
    try:
        await service.deactivate_account(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
