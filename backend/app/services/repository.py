"""
CodeLens - Repository Service
Business logic for repository upload, validation, and analysis orchestration.
"""

import asyncio
import os
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse
from uuid import UUID

import git

from app.core.config import settings
from app.core.exceptions import (
    RepositoryAnalysisError,
    RepositoryNotFoundError,
)
from app.models.repository import Repository, RepositoryStatus
from app.repositories.repository import RepositoryRepository
from app.schemas.repository import RepositoryCreate, RepositoryResponse
from app.tasks.analysis import analyze_repository


class RepositoryService:
    """Service for repository lifecycle management.

    Orchestrates:
    - Upload validation (size, format, URL validity)
    - Git cloning and ZIP extraction
    - Analysis pipeline kickoff
    - Cleanup and error handling
    """

    def __init__(self, repo_repo: RepositoryRepository) -> None:
        self._repo = repo_repo
        self._upload_dir = Path(settings.upload_dir)
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Upload from GitHub URL
    # ------------------------------------------------------------------
    async def create_from_github(
        self,
        owner_id: UUID,
        data: RepositoryCreate,
    ) -> RepositoryResponse:
        """Clone a GitHub repository and create a tracking record.

        Flow:
        1. Validate GitHub URL.
        2. Create DB record with PENDING status.
        3. Clone repository to temp directory.
        4. Validate size.
        5. Move to permanent storage.
        6. Update DB with path and queue analysis.

        Args:
            owner_id: UUID of the uploading user.
            data: RepositoryCreate with GitHub URL.

        Returns:
            RepositoryResponse with status and metadata.

        Raises:
            RepositoryAnalysisError: If URL is invalid or clone fails.
        """
        url = str(data.source_url)
        self._validate_github_url(url)

        parsed = urlparse(url)
        path_parts = parsed.path.strip("/").split("/")
        if len(path_parts) < 2:
            raise RepositoryAnalysisError("Invalid GitHub URL format.")
        repo_name = data.name or path_parts[-1].replace(".git", "")

        db_repo = await self._repo.create(
            owner_id=owner_id,
            name=repo_name,
            source_type="github",
            source_url=url,
            description=data.description,
        )

        temp_dir = tempfile.mkdtemp(prefix=f"codelens_{db_repo.id}_")
        try:
            clone_path = Path(temp_dir) / repo_name
            await self._clone_repository(url, str(clone_path))

            repo_size = self._get_directory_size(clone_path)
            if repo_size > settings.max_repo_size_bytes:
                raise RepositoryAnalysisError(
                    f"Repository exceeds {settings.max_repo_size_mb}MB limit."
                )

            permanent_path = self._upload_dir / str(db_repo.id)
            shutil.move(str(clone_path), str(permanent_path))

            await self._repo.update_local_path(db_repo.id, str(permanent_path))
            await self._repo.update_status(
                db_repo.id,
                RepositoryStatus.PENDING,
                "Clone successful. Queued for analysis.",
            )

            # Trigger background analysis
            await self._enqueue_analysis(db_repo.id)

            # Refresh to get updated status
            refreshed = await self._repo.get_by_id_admin(db_repo.id)
            return RepositoryResponse.model_validate(refreshed)

        except Exception as exc:
            await self._repo.update_status(
                db_repo.id,
                RepositoryStatus.FAILED,
                f"Clone failed: {str(exc)}",
            )
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise RepositoryAnalysisError(f"Failed to clone repository: {exc}")

    # ------------------------------------------------------------------
    # Upload from ZIP
    # ------------------------------------------------------------------
    async def create_from_zip(
        self,
        owner_id: UUID,
        name: str,
        zip_file_path: str,
        description: Optional[str] = None,
    ) -> RepositoryResponse:
        """Extract a ZIP upload and create a tracking record.

        Args:
            owner_id: UUID of the uploading user.
            name: Repository name.
            zip_file_path: Path to uploaded ZIP file.
            description: Optional description.

        Returns:
            RepositoryResponse with status and metadata.

        Raises:
            RepositoryAnalysisError: If ZIP is invalid or extraction fails.
        """
        zip_path = Path(zip_file_path)
        if not zip_path.exists():
            raise RepositoryAnalysisError("ZIP file not found.")

        self._validate_zip_file(zip_path)

        db_repo = await self._repo.create(
            owner_id=owner_id,
            name=name,
            source_type="zip",
            source_url=zip_path.name,
            description=description,
        )

        try:
            extract_path = self._upload_dir / str(db_repo.id)
            extract_path.mkdir(parents=True, exist_ok=True)
            await self._extract_zip(zip_path, extract_path)

            repo_size = self._get_directory_size(extract_path)
            if repo_size > settings.max_repo_size_bytes:
                shutil.rmtree(extract_path, ignore_errors=True)
                raise RepositoryAnalysisError(
                    f"Extracted repository exceeds {settings.max_repo_size_mb}MB limit."
                )

            await self._repo.update_local_path(db_repo.id, str(extract_path))
            await self._repo.update_status(
                db_repo.id,
                RepositoryStatus.PENDING,
                "Extraction successful. Queued for analysis.",
            )

            # Trigger background analysis
            await self._enqueue_analysis(db_repo.id)

            refreshed = await self._repo.get_by_id_admin(db_repo.id)
            return RepositoryResponse.model_validate(refreshed)

        except Exception as exc:
            await self._repo.update_status(
                db_repo.id,
                RepositoryStatus.FAILED,
                f"Extraction failed: {str(exc)}",
            )
            extract_path = self._upload_dir / str(db_repo.id)
            shutil.rmtree(extract_path, ignore_errors=True)
            raise RepositoryAnalysisError(f"Failed to extract ZIP: {exc}")

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------
    async def get_repository(
        self,
        repo_id: UUID,
        owner_id: UUID,
    ) -> RepositoryResponse:
        """Fetch a repository by ID, verifying ownership."""
        repo = await self._repo.get_by_id(repo_id, owner_id)
        if repo is None:
            raise RepositoryNotFoundError(
                f"Repository \'{repo_id}\' not found or access denied."
            )
        return RepositoryResponse.model_validate(repo)

    async def list_repositories(
        self,
        owner_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> list[RepositoryResponse]:
        """List all repositories owned by a user."""
        repos = await self._repo.list_by_owner(owner_id, skip=skip, limit=limit)
        return [RepositoryResponse.model_validate(r) for r in repos]

    # ------------------------------------------------------------------
    # Deletion
    # ------------------------------------------------------------------
    async def delete_repository(
        self,
        repo_id: UUID,
        owner_id: UUID,
    ) -> None:
        """Delete a repository and its local files."""
        repo = await self._repo.get_by_id(repo_id, owner_id)
        if repo is None:
            raise RepositoryNotFoundError(
                f"Repository \'{repo_id}\' not found or access denied."
            )

        if repo.local_path:
            path = Path(repo.local_path)
            if path.exists():
                shutil.rmtree(path, ignore_errors=True)

        await self._repo.delete(repo_id, owner_id)

    # ------------------------------------------------------------------
    # Private Helpers
    # ------------------------------------------------------------------
    def _validate_github_url(self, url: str) -> None:
        """Ensure URL is a valid public GitHub repository URL."""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise RepositoryAnalysisError("URL must use HTTP or HTTPS.")
        if parsed.netloc not in ("github.com", "www.github.com"):
            raise RepositoryAnalysisError("Only GitHub repositories are supported.")
        if ".git" in parsed.path and not parsed.path.endswith(".git"):
            raise RepositoryAnalysisError("Invalid repository path.")

    def _validate_zip_file(self, zip_path: Path) -> None:
        """Validate ZIP file and check for zip bomb."""
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                total_uncompressed = sum(info.file_size for info in zf.infolist())
                total_compressed = sum(info.compress_size for info in zf.infolist())

                if total_uncompressed > settings.max_repo_size_bytes:
                    raise RepositoryAnalysisError(
                        f"ZIP contents exceed {settings.max_repo_size_mb}MB limit."
                    )

                if total_compressed > 0 and total_uncompressed / total_compressed > 100:
                    raise RepositoryAnalysisError(
                        "Potential zip bomb detected (compression ratio too high)."
                    )

                for info in zf.infolist():
                    if info.filename.startswith("/") or ".." in info.filename:
                        raise RepositoryAnalysisError(
                            "ZIP contains unsafe file paths."
                        )

        except zipfile.BadZipFile:
            raise RepositoryAnalysisError("Invalid or corrupted ZIP file.")

    async def _clone_repository(self, url: str, target_path: str) -> None:
        """Clone a Git repository asynchronously via thread pool."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: git.Repo.clone_from(
                url=url,
                to_path=target_path,
                depth=1,
                single_branch=True,
                no_checkout=False,
            ),
        )

    async def _extract_zip(self, zip_path: Path, target_path: Path) -> None:
        """Extract a ZIP file asynchronously via thread pool."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: zipfile.ZipFile(zip_path, "r").extractall(target_path),
        )

    def _get_directory_size(self, path: Path) -> int:
        """Calculate total size of a directory in bytes."""
        total = 0
        for entry in os.scandir(path):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir():
                total += self._get_directory_size(Path(entry.path))
        return total

    async def _enqueue_analysis(self, repo_id: UUID) -> None:
        """Trigger background analysis for a repository.

        For MVP: runs analysis in a background asyncio task.
        For production: replace with ARQ enqueue_job.
        """
        # Create background task for analysis
        # This runs concurrently without blocking the HTTP response
        asyncio.create_task(
            analyze_repository({}, str(repo_id))
        )
