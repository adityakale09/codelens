"""
CodeLens - Repository Repository
Async data access layer for Repository entities.
"""

from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.repository import Repository, RepositoryStatus


class RepositoryRepository:
    """Repository for Repository CRUD and query operations.

    All database interaction for the Repository domain is centralized here.
    Every query is scoped to an owner_id for multi-tenant isolation.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    async def create(
        self,
        owner_id: UUID,
        name: str,
        source_type: str,
        source_url: Optional[str] = None,
        description: Optional[str] = None,
        local_path: Optional[str] = None,
    ) -> Repository:
        """Create a new repository record.

        Args:
            owner_id: UUID of the uploading user.
            name: Repository name (from GitHub or ZIP filename).
            source_type: "github" or "zip".
            source_url: GitHub URL or original filename.
            description: Optional user-provided description.
            local_path: Filesystem path to cloned/extracted repo.

        Returns:
            Newly created Repository instance.
        """
        repo = Repository(
            owner_id=owner_id,
            name=name,
            source_type=source_type,
            source_url=source_url,
            description=description,
            local_path=local_path,
            status=RepositoryStatus.PENDING,
        )
        self._session.add(repo)
        await self._session.flush()
        await self._session.refresh(repo)
        return repo

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    async def get_by_id(self, repo_id: UUID, owner_id: UUID) -> Optional[Repository]:
        """Fetch a repository by ID, scoped to owner.

        Args:
            repo_id: Repository UUID.
            owner_id: Owner UUID for access control.

        Returns:
            Repository or None if not found / not owned.
        """
        result = await self._session.execute(
            select(Repository)
            .where(Repository.id == repo_id)
            .where(Repository.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id_admin(self, repo_id: UUID) -> Optional[Repository]:
        """Fetch any repository by ID (admin use only).

        Args:
            repo_id: Repository UUID.

        Returns:
            Repository or None.
        """
        result = await self._session.execute(
            select(Repository).where(Repository.id == repo_id)
        )
        return result.scalar_one_or_none()

    async def list_by_owner(
        self,
        owner_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Repository]:
        """List all repositories owned by a user.

        Args:
            owner_id: User UUID.
            skip: Pagination offset.
            limit: Max records.

        Returns:
            List of Repository instances ordered by creation date (newest first).
        """
        result = await self._session.execute(
            select(Repository)
            .where(Repository.owner_id == owner_id)
            .order_by(Repository.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_by_status(
        self,
        status: RepositoryStatus,
        limit: int = 100,
    ) -> List[Repository]:
        """List repositories by analysis status (for background workers).

        Args:
            status: RepositoryStatus to filter by.
            limit: Max records to fetch.

        Returns:
            List of Repository instances.
        """
        result = await self._session.execute(
            select(Repository)
            .where(Repository.status == status)
            .order_by(Repository.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    async def update_status(
        self,
        repo_id: UUID,
        status: RepositoryStatus,
        status_message: Optional[str] = None,
    ) -> bool:
        """Atomic status transition for the analysis pipeline.

        Args:
            repo_id: Repository UUID.
            status: New status value.
            status_message: Optional human-readable message.

        Returns:
            True if repository existed and was updated.
        """
        updates = {"status": status}
        if status_message is not None:
            updates["status_message"] = status_message

        result = await self._session.execute(
            update(Repository)
            .where(Repository.id == repo_id)
            .values(**updates)
        )
        await self._session.flush()
        return result.rowcount > 0

    async def update_analysis_results(
        self,
        repo_id: UUID,
        language_stats: Optional[Dict[str, Any]] = None,
        architecture_map: Optional[Dict[str, Any]] = None,
        symbol_index: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """Persist analysis results from the Repository Intelligence Engine.

        Args:
            repo_id: Repository UUID.
            language_stats: Language detection output.
            architecture_map: Module dependency graph.
            symbol_index: Extracted symbols.

        Returns:
            True if repository existed and was updated.
        """
        updates: Dict[str, Any] = {}
        if language_stats is not None:
            updates["language_stats"] = language_stats
        if architecture_map is not None:
            updates["architecture_map"] = architecture_map
        if symbol_index is not None:
            updates["symbol_index"] = symbol_index

        if not updates:
            return True

        result = await self._session.execute(
            update(Repository)
            .where(Repository.id == repo_id)
            .values(**updates)
        )
        await self._session.flush()
        return result.rowcount > 0

    async def update_local_path(
        self,
        repo_id: UUID,
        local_path: str,
    ) -> bool:
        """Update the local filesystem path after clone/extraction.

        Args:
            repo_id: Repository UUID.
            local_path: New filesystem path.

        Returns:
            True if repository existed and was updated.
        """
        result = await self._session.execute(
            update(Repository)
            .where(Repository.id == repo_id)
            .values(local_path=local_path)
        )
        await self._session.flush()
        return result.rowcount > 0

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------
    async def delete(self, repo_id: UUID, owner_id: UUID) -> bool:
        """Hard-delete a repository record and its associated data.

        Args:
            repo_id: Repository UUID.
            owner_id: Owner UUID for access control.

        Returns:
            True if repository existed and was deleted.
        """
        result = await self._session.execute(
            select(Repository)
            .where(Repository.id == repo_id)
            .where(Repository.owner_id == owner_id)
        )
        repo = result.scalar_one_or_none()
        if repo is None:
            return False
        await self._session.delete(repo)
        await self._session.flush()
        return True
