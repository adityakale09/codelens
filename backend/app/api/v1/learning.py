"""
CodeLens - Learning API Routes
Endpoints for curriculum, lessons, quizzes, challenges, and progress.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.core.exceptions import RepositoryNotFoundError
from app.models.user import User
from app.repositories.lesson import LessonRepository
from app.repositories.repository import RepositoryRepository
from app.schemas.learning import (
    ChallengeResponse,
    ChallengeResult,
    ChallengeSubmission,
    HintRequest,
    HintResponse,
    LessonListItem,
    LessonResponse,
    ProgressResponse,
    ProgressUpdate,
    QuizResponse,
    QuizResult,
    QuizSubmission,
    RoadmapResponse,
)
from app.services.learning import LearningService

router = APIRouter(prefix="/learning", tags=["Learning"])


def _get_learning_service(db: AsyncSession) -> LearningService:
    return LearningService(
        LessonRepository(db),
        RepositoryRepository(db),
    )


@router.post(
    "/roadmap/{repo_id}",
    response_model=RoadmapResponse,
    summary="Generate learning roadmap",
)
async def generate_roadmap(
    repo_id: UUID,
    user_level: str = "intermediate",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> RoadmapResponse:
    """Generate a personalized learning roadmap for a repository."""
    service = _get_learning_service(db)
    try:
        return await service.generate_curriculum(repo_id, current_user.id, user_level)
    except RepositoryNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get(
    "/lessons/{repo_id}",
    response_model=List[LessonListItem],
    summary="List lessons",
)
async def list_lessons(
    repo_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[LessonListItem]:
    """List all lessons for a repository."""
    service = _get_learning_service(db)
    return await service.list_lessons(repo_id, current_user.id)


@router.get(
    "/lessons/detail/{lesson_id}",
    response_model=LessonResponse,
    summary="Get lesson",
)
async def get_lesson(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> LessonResponse:
    """Fetch a lesson with full content."""
    service = _get_learning_service(db)
    try:
        return await service.get_lesson(lesson_id, current_user.id)
    except RepositoryNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get(
    "/quiz/{lesson_id}",
    response_model=Optional[QuizResponse],
    summary="Get quiz",
)
async def get_quiz(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Optional[QuizResponse]:
    """Get quiz for a lesson."""
    service = _get_learning_service(db)
    return await service.get_quiz(lesson_id)


@router.post(
    "/quiz/{quiz_id}/submit",
    response_model=QuizResult,
    summary="Submit quiz",
)
async def submit_quiz(
    quiz_id: UUID,
    submission: QuizSubmission,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> QuizResult:
    """Submit quiz answers."""
    service = _get_learning_service(db)
    try:
        return await service.submit_quiz(quiz_id, current_user.id, submission)
    except RepositoryNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get(
    "/challenge/{challenge_id}",
    response_model=Optional[ChallengeResponse],
    summary="Get challenge",
)
async def get_challenge(
    challenge_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Optional[ChallengeResponse]:
    """Fetch a coding challenge."""
    service = _get_learning_service(db)
    return await service.get_challenge(challenge_id)


@router.post(
    "/challenge/{challenge_id}/submit",
    response_model=ChallengeResult,
    summary="Submit challenge",
)
async def submit_challenge(
    challenge_id: UUID,
    submission: ChallengeSubmission,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ChallengeResult:
    """Submit challenge code."""
    service = _get_learning_service(db)
    try:
        return await service.submit_challenge(challenge_id, current_user.id, submission)
    except RepositoryNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post(
    "/hint",
    response_model=HintResponse,
    summary="Get hint",
)
async def get_hint(
    request: HintRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> HintResponse:
    """Request a hint for a challenge."""
    service = _get_learning_service(db)
    return await service.get_hint(request)


@router.get(
    "/progress/{repo_id}",
    response_model=List[ProgressResponse],
    summary="Get progress",
)
async def get_progress(
    repo_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[ProgressResponse]:
    """Get learning progress for a repository."""
    service = _get_learning_service(db)
    return await service.get_progress(current_user.id, repo_id)
