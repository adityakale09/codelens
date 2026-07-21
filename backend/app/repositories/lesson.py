"""
CodeLens - Lesson Repository
Async data access layer for learning content.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lesson import Lesson
from app.models.quiz import Quiz
from app.models.challenge import Challenge
from app.models.progress import Progress


class LessonRepository:
    """Repository for Lesson, Quiz, Challenge, and Progress operations."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ------------------------------------------------------------------
    # Lessons
    # ------------------------------------------------------------------
    async def create_lesson(self, **kwargs) -> Lesson:
        lesson = Lesson(**kwargs)
        self._session.add(lesson)
        await self._session.flush()
        await self._session.refresh(lesson)
        return lesson

    async def get_lesson(self, lesson_id: UUID) -> Optional[Lesson]:
        result = await self._session.execute(
            select(Lesson).where(Lesson.id == lesson_id)
        )
        return result.scalar_one_or_none()

    async def list_lessons_by_repo(
        self,
        repo_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Lesson]:
        result = await self._session.execute(
            select(Lesson)
            .where(Lesson.repo_id == repo_id)
            .order_by(Lesson.order_index)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def delete_lesson(self, lesson_id: UUID) -> bool:
        lesson = await self.get_lesson(lesson_id)
        if lesson is None:
            return False
        await self._session.delete(lesson)
        await self._session.flush()
        return True

    # ------------------------------------------------------------------
    # Quizzes
    # ------------------------------------------------------------------
    async def create_quiz(self, **kwargs) -> Quiz:
        quiz = Quiz(**kwargs)
        self._session.add(quiz)
        await self._session.flush()
        await self._session.refresh(quiz)
        return quiz

    async def get_quiz(self, quiz_id: UUID) -> Optional[Quiz]:
        result = await self._session.execute(
            select(Quiz).where(Quiz.id == quiz_id)
        )
        return result.scalar_one_or_none()

    async def get_quiz_by_lesson(self, lesson_id: UUID) -> Optional[Quiz]:
        result = await self._session.execute(
            select(Quiz).where(Quiz.lesson_id == lesson_id)
        )
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # Challenges
    # ------------------------------------------------------------------
    async def create_challenge(self, **kwargs) -> Challenge:
        challenge = Challenge(**kwargs)
        self._session.add(challenge)
        await self._session.flush()
        await self._session.refresh(challenge)
        return challenge

    async def get_challenge(self, challenge_id: UUID) -> Optional[Challenge]:
        result = await self._session.execute(
            select(Challenge).where(Challenge.id == challenge_id)
        )
        return result.scalar_one_or_none()

    async def list_challenges_by_lesson(
        self,
        lesson_id: UUID,
    ) -> List[Challenge]:
        result = await self._session.execute(
            select(Challenge).where(Challenge.lesson_id == lesson_id)
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Progress
    # ------------------------------------------------------------------
    async def get_or_create_progress(
        self,
        user_id: UUID,
        repo_id: UUID,
        lesson_id: Optional[UUID] = None,
        challenge_id: Optional[UUID] = None,
    ) -> Progress:
        """Get existing progress or create a new one."""
        stmt = select(Progress).where(
            Progress.user_id == user_id,
            Progress.repo_id == repo_id,
        )
        if lesson_id:
            stmt = stmt.where(Progress.lesson_id == lesson_id)
        if challenge_id:
            stmt = stmt.where(Progress.challenge_id == challenge_id)

        result = await self._session.execute(stmt)
        progress = result.scalar_one_or_none()

        if progress is None:
            progress = Progress(
                user_id=user_id,
                repo_id=repo_id,
                lesson_id=lesson_id,
                challenge_id=challenge_id,
                status="not_started",
            )
            self._session.add(progress)
            await self._session.flush()
            await self._session.refresh(progress)

        return progress

    async def update_progress(
        self,
        progress_id: UUID,
        **updates,
    ) -> Optional[Progress]:
        await self._session.execute(
            update(Progress)
            .where(Progress.id == progress_id)
            .values(**updates)
        )
        await self._session.flush()

        result = await self._session.execute(
            select(Progress).where(Progress.id == progress_id)
        )
        return result.scalar_one_or_none()

    async def get_progress_by_user_repo(
        self,
        user_id: UUID,
        repo_id: UUID,
    ) -> List[Progress]:
        result = await self._session.execute(
            select(Progress)
            .where(Progress.user_id == user_id)
            .where(Progress.repo_id == repo_id)
        )
        return list(result.scalars().all())
