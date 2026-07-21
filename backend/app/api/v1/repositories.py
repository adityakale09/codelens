"""
CodeLens - Repository API Routes
Endpoints for repository upload, listing, status, and management.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.core.exceptions import (
    RepositoryAnalysisError,
    RepositoryNotFoundError,
)
from app.models.user import User
from app.repositories.repository import RepositoryRepository
from app.schemas.repository import (
    RepositoryCreate,
    RepositoryResponse,
)
from app.services.repository import RepositoryService

router = APIRouter(prefix="/repositories", tags=["Repositories"])


def _get_repo_service(db: AsyncSession) -> RepositoryService:
    """Factory to build a RepositoryService with injected repository."""
    return RepositoryService(RepositoryRepository(db))


# ---------------------------------------------------------------------------
# POST /repositories/github
# ---------------------------------------------------------------------------
@router.post(
    "/github",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload from GitHub URL",
    description="Clone a public GitHub repository for analysis.",
)
async def create_from_github(
    data: RepositoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> RepositoryResponse:
    """Create a repository by cloning from GitHub.

    - **source_url**: Public GitHub repository URL.
    - **name**: Optional override for repository name.
    - **description**: Optional description.
    """
    service = _get_repo_service(db)
    try:
        return await service.create_from_github(current_user.id, data)
    except RepositoryAnalysisError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


# ---------------------------------------------------------------------------
# POST /repositories/upload
# ---------------------------------------------------------------------------
@router.post(
    "/upload",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload ZIP archive",
    description="Upload a ZIP file containing source code for analysis.",
)
async def create_from_zip(
    name: str = Form(..., description="Repository name"),
    description: str = Form(None, description="Optional description"),
    file: UploadFile = File(..., description="ZIP archive containing source code"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> RepositoryResponse:
    """Create a repository from a ZIP file upload.

    - **name**: Name for the repository.
    - **description**: Optional description.
    - **file**: ZIP archive (max 50MB).
    """
    # Validate file type
    if not file.filename.endswith(".zip"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only ZIP files are supported.",
        )

    # Save uploaded file temporarily
    import tempfile
    from pathlib import Path

    temp_path = Path(tempfile.gettempdir()) / f"codelens_upload_{file.filename}"
    try:
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)

        service = _get_repo_service(db)
        return await service.create_from_zip(
            owner_id=current_user.id,
            name=name,
            zip_file_path=str(temp_path),
            description=description,
        )
    except RepositoryAnalysisError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    finally:
        # Clean up temp file
        if temp_path.exists():
            temp_path.unlink()


# ---------------------------------------------------------------------------
# GET /repositories
# ---------------------------------------------------------------------------
@router.get(
    "",
    response_model=List[RepositoryResponse],
    summary="List repositories",
    description="List all repositories owned by the authenticated user.",
)
async def list_repositories(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[RepositoryResponse]:
    """List user\'s repositories with pagination.

    - **skip**: Number of records to skip.
    - **limit**: Maximum records to return.
    """
    service = _get_repo_service(db)
    return await service.list_repositories(
        owner_id=current_user.id,
        skip=skip,
        limit=limit,
    )


# ---------------------------------------------------------------------------
# GET /repositories/{repo_id}
# ---------------------------------------------------------------------------
@router.get(
    "/{repo_id}",
    response_model=RepositoryResponse,
    summary="Get repository",
    description="Retrieve a specific repository by ID.",
)
async def get_repository(
    repo_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> RepositoryResponse:
    """Fetch a repository by ID.

    Users may only access their own repositories.
    """
    service = _get_repo_service(db)
    try:
        return await service.get_repository(repo_id, current_user.id)
    except RepositoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ---------------------------------------------------------------------------
# DELETE /repositories/{repo_id}
# ---------------------------------------------------------------------------
@router.delete(
    "/{repo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete repository",
    description="Delete a repository and all associated data.",
)
async def delete_repository(
    repo_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Delete a repository and its local files.

    This action is irreversible.
    """
    service = _get_repo_service(db)
    try:
        await service.delete_repository(repo_id, current_user.id)
    except RepositoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
