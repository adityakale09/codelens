"""
CodeLens - User Service
Business logic for user registration, authentication, and profile management.
"""

from datetime import timedelta
from typing import Optional
from uuid import UUID

from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    DuplicateEmailError,
    UserNotFoundError,
)
from app.core.security import (
    create_access_token,
    decode_access_token_safe,
    get_password_hash,
    verify_password,
)
from app.repositories.user import UserRepository
from app.schemas.user import Token, UserCreate, UserResponse, UserUpdate


class UserService:
    """Service for all user-related business operations.

    Orchestrates repositories, security utilities, and domain rules.
    No direct database or HTTP logic here.
    """

    def __init__(self, user_repo: UserRepository) -> None:
        """Inject UserRepository dependency.

        Args:
            user_repo: Initialized UserRepository with active session.
        """
        self._repo = user_repo

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------
    async def register(self, user_in: UserCreate) -> UserResponse:
        """Register a new user account.

        Flow:
        1. Check email uniqueness.
        2. Hash password.
        3. Persist user via repository.
        4. Return public user data.

        Args:
            user_in: Validated registration data.

        Returns:
            Public user representation.

        Raises:
            DuplicateEmailError: If email already registered.
        """
        if await self._repo.exists_by_email(user_in.email):
            raise DuplicateEmailError(
                f"Email '{user_in.email}' is already registered."
            )

        hashed_pw = get_password_hash(user_in.password)
        user = await self._repo.create(
            email=user_in.email,
            hashed_password=hashed_pw,
            full_name=user_in.full_name,
        )
        return UserResponse.model_validate(user)

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------
    async def authenticate(self, email: str, password: str) -> Token:
        """Verify credentials and issue JWT access token.

        Args:
            email: User\'s registered email.
            password: Plain password from login form.

        Returns:
            JWT Token with expiry metadata.

        Raises:
            AuthenticationError: If credentials are invalid or account disabled.
        """
        user = await self._repo.get_by_email(email)
        if user is None:
            raise AuthenticationError("Invalid email or password.")

        if not user.is_active:
            raise AuthenticationError("Account is disabled.")

        if not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password.")

        access_token = create_access_token(subject=str(user.id))
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.jwt_access_token_expire_minutes * 60,
        )

    # ------------------------------------------------------------------
    # Profile Retrieval
    # ------------------------------------------------------------------
    async def get_user(self, user_id: UUID) -> UserResponse:
        """Fetch public profile by user ID.

        Args:
            user_id: UUID of the user.

        Returns:
            Public user representation.

        Raises:
            UserNotFoundError: If user does not exist.
        """
        user = await self._repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(f"User with id '{user_id}' not found.")
        return UserResponse.model_validate(user)

    async def get_user_by_email(self, email: str) -> UserResponse:
        """Fetch public profile by email.

        Args:
            email: Registered email address.

        Returns:
            Public user representation.

        Raises:
            UserNotFoundError: If no user has this email.
        """
        user = await self._repo.get_by_email(email)
        if user is None:
            raise UserNotFoundError(f"User with email '{email}' not found.")
        return UserResponse.model_validate(user)

    # ------------------------------------------------------------------
    # Profile Updates
    # ------------------------------------------------------------------
    async def update_profile(
        self,
        user_id: UUID,
        update_data: UserUpdate,
    ) -> UserResponse:
        """Update user profile fields.

        Only provided fields are modified. Email uniqueness is enforced.

        Args:
            user_id: UUID of user to update.
            update_data: Partial update payload.

        Returns:
            Updated public user representation.

        Raises:
            UserNotFoundError: If user does not exist.
            DuplicateEmailError: If new email is already taken.
        """
        existing = await self._repo.get_by_id(user_id)
        if existing is None:
            raise UserNotFoundError(f"User with id '{user_id}' not found.")

        # Check email uniqueness if changing email
        if update_data.email and update_data.email != existing.email:
            if await self._repo.exists_by_email(update_data.email):
                raise DuplicateEmailError(
                    f"Email '{update_data.email}' is already in use."
                )

        hashed_pw = None
        if update_data.password:
            hashed_pw = get_password_hash(update_data.password)

        updated = await self._repo.update(
            user_id=user_id,
            email=update_data.email,
            full_name=update_data.full_name,
            hashed_password=hashed_pw,
        )
        return UserResponse.model_validate(updated)

    # ------------------------------------------------------------------
    # Account Management
    # ------------------------------------------------------------------
    async def deactivate_account(self, user_id: UUID) -> None:
        """Soft-delete a user account.

        Args:
            user_id: UUID of user to deactivate.

        Raises:
            UserNotFoundError: If user does not exist.
        """
        success = await self._repo.delete(user_id)
        if not success:
            raise UserNotFoundError(f"User with id '{user_id}' not found.")

    # ------------------------------------------------------------------
    # Token Validation
    # ------------------------------------------------------------------
    @staticmethod
    def verify_token(token: str) -> Optional[UUID]:
        """Validate a JWT and extract the user ID.

        Args:
            token: JWT string from Authorization header.

        Returns:
            User UUID if token is valid, None otherwise.
        """
        payload = decode_access_token_safe(token)
        if payload is None:
            return None
        try:
            return UUID(payload.sub)
        except ValueError:
            return None
