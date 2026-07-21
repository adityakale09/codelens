"""
CodeLens - User Repository
Async data access layer for User entities.
"""

from typing import Optional, List
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """Repository for User CRUD and query operations.

    All database interaction for the User domain is centralized here.
    Services depend on this repository, not SQLAlchemy directly.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Inject an async database session.

        Args:
            session: SQLAlchemy AsyncSession from FastAPI dependency.
        """
        self._session = session

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    async def create(self, email: str, hashed_password: str, full_name: Optional[str] = None) -> User:
        """Create a new user record.

        Args:
            email: Unique email address.
            hashed_password: Pre-hashed password (hashing happens in service layer).
            full_name: Optional display name.

        Returns:
            The newly created User instance (attached to session).
        """
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
        )
        self._session.add(user)
        await self._session.flush()   # Generate UUID without committing
        await self._session.refresh(user)
        return user

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Fetch a user by primary key.

        Args:
            user_id: UUID of the user.

        Returns:
            User instance or None if not found.
        """
        result = await self._session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """Fetch a user by email address.

        Args:
            email: Email to look up (case-sensitive exact match).

        Returns:
            User instance or None if not found.
        """
        result = await self._session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
    ) -> List[User]:
        """Paginated list of users.

        Args:
            skip: Number of records to skip (offset).
            limit: Maximum records to return.
            active_only: If True, filter out inactive users.

        Returns:
            List of User instances.
        """
        stmt = select(User)
        if active_only:
            stmt = stmt.where(User.is_active.is_(True))
        stmt = stmt.offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    async def update(
        self,
        user_id: UUID,
        email: Optional[str] = None,
        full_name: Optional[str] = None,
        hashed_password: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Optional[User]:
        """Partial update of a user record.

        Only provided fields are updated. Returns the updated user
        or None if user_id does not exist.

        Args:
            user_id: UUID of user to update.
            email: New email (optional).
            full_name: New display name (optional).
            hashed_password: New bcrypt hash (optional).
            is_active: New active status (optional).

        Returns:
            Updated User or None.
        """
        updates: dict = {}
        if email is not None:
            updates["email"] = email
        if full_name is not None:
            updates["full_name"] = full_name
        if hashed_password is not None:
            updates["hashed_password"] = hashed_password
        if is_active is not None:
            updates["is_active"] = is_active

        if not updates:
            return await self.get_by_id(user_id)

        await self._session.execute(
            update(User)
            .where(User.id == user_id)
            .values(**updates)
        )
        await self._session.flush()
        return await self.get_by_id(user_id)

    # ------------------------------------------------------------------
    # Delete (soft)
    # ------------------------------------------------------------------
    async def delete(self, user_id: UUID) -> bool:
        """Soft-delete a user by setting is_active=False.

        Args:
            user_id: UUID of user to deactivate.

        Returns:
            True if user existed and was deactivated, False otherwise.
        """
        user = await self.get_by_id(user_id)
        if user is None:
            return False
        user.is_active = False
        await self._session.flush()
        return True

    # ------------------------------------------------------------------
    # Existence checks
    # ------------------------------------------------------------------
    async def exists_by_email(self, email: str) -> bool:
        """Check if a user with given email already exists.

        Args:
            email: Email to check.

        Returns:
            True if any user (active or inactive) has this email.
        """
        result = await self._session.execute(
            select(User.id).where(User.email == email)
        )
        return result.scalar_one_or_none() is not None
