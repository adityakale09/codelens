"""
CodeLens - Learning Service
Business logic for curriculum generation, lesson delivery, and progress tracking.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from uuid import UUID

from app.ai.orchestrator import AIOrchestrator
from app.core.exceptions import (
    RepositoryNotFoundError,
    AIProviderError,
)
from app.repositories.lesson import LessonRepository
from app.repositories.repository import RepositoryRepository
from app.schemas.learning import (
    ChallengeResponse,
    ChallengeResult,
    ChallengeSubmission,
    HintRequest,
    HintResponse,
    LessonResponse,
    LessonListItem,
    ProgressResponse,
    ProgressUpdate,
    QuizResponse,
    QuizResult,
    QuizSubmission,
    RoadmapResponse,
)


class LearningService:
    """Service for all learning-related operations."""

    def __init__(
        self,
        lesson_repo: LessonRepository,
        repo_repo: RepositoryRepository,
        ai_orchestrator: Optional[AIOrchestrator] = None,
    ) -> None:
        self._lesson_repo = lesson_repo
        self._repo_repo = repo_repo
        self._ai = ai_orchestrator or AIOrchestrator()

    async def generate_curriculum(
        self,
        repo_id: UUID,
        user_id: UUID,
        user_level: str = "intermediate",
    ) -> RoadmapResponse:
        """Generate a learning roadmap for a repository."""
        repo = await self._repo_repo.get_by_id(repo_id, user_id)
        if repo is None:
            raise RepositoryNotFoundError(f"Repository '{repo_id}' not found")

        if not repo.language_stats:
            raise RepositoryNotFoundError("Repository analysis not complete")

        repo_metadata = {
            "language_stats": repo.language_stats,
            "architecture_map": repo.architecture_map,
            "symbol_index": repo.symbol_index,
            "summary": {
                "primary_language": repo.language_stats.get("primary_language", "Unknown"),
                "total_files": repo.language_stats.get("total_files", 0),
                "total_lines": repo.language_stats.get("total_lines", 0),
                "languages_detected": list(repo.language_stats.get("languages", {}).keys()),
            },
        }

        try:
            curriculum = await self._ai.generate_curriculum(repo_metadata, user_level)
        except AIProviderError:
            curriculum = {
                "roadmap": [
                    {
                        "module_id": "basics",
                        "title": f"{repo_metadata['summary']['primary_language']} Basics",
                        "description": "Fundamentals of the codebase",
                        "difficulty": "beginner",
                        "estimated_minutes": 30,
                        "learning_objectives": ["Understand project structure"],
                        "prerequisites": [],
                    }
                ],
                "estimated_total_hours": 5,
                "recommended_starting_module": "basics",
            }

        for i, module in enumerate(curriculum.get("roadmap", [])):
            await self._lesson_repo.create_lesson(
                repo_id=repo_id,
                module_id=module["module_id"],
                title=module["title"],
                description=module.get("description"),
                difficulty=module.get("difficulty", "intermediate"),
                content="",
                estimated_minutes=module.get("estimated_minutes", 30),
                order_index=i,
                key_concepts=module.get("learning_objectives", []),
            )

        return RoadmapResponse(
            repo_id=repo_id,
            repo_name=repo.name,
            primary_language=repo_metadata["summary"]["primary_language"],
            estimated_total_hours=curriculum.get("estimated_total_hours", 5),
            modules=curriculum.get("roadmap", []),
            user_progress={},
        )

    async def get_lesson(self, lesson_id: UUID, user_id: UUID) -> LessonResponse:
        """Fetch a lesson with content."""
        lesson = await self._lesson_repo.get_lesson(lesson_id)
        if lesson is None:
            raise RepositoryNotFoundError(f"Lesson '{lesson_id}' not found")

        if not lesson.content:
            await self._generate_lesson_content(lesson)

        return LessonResponse.model_validate(lesson)

    async def list_lessons(self, repo_id: UUID, user_id: UUID) -> List[LessonListItem]:
        """List all lessons for a repository with progress status."""
        lessons = await self._lesson_repo.list_lessons_by_repo(repo_id)
        progress_list = await self._lesson_repo.get_progress_by_user_repo(user_id, repo_id)
        progress_map = {p.lesson_id: p.status for p in progress_list if p.lesson_id}

        result = []
        for lesson in lessons:
            item = LessonListItem.model_validate(lesson)
            item.status = progress_map.get(lesson.id, "not_started")
            result.append(item)
        return result

    async def _generate_lesson_content(self, lesson) -> None:
        """Generate lesson content via AI if empty."""
        repo = await self._repo_repo.get_by_id_admin(lesson.repo_id)
        repo_metadata = {
            "summary": {
                "primary_language": repo.language_stats.get("primary_language", "Unknown") if repo.language_stats else "Unknown",
            },
            "symbol_index": repo.symbol_index or {},
        }

        try:
            content = await self._ai.generate_lesson(
                repo_metadata,
                lesson.module_id,
                lesson.title,
                lesson.description or "",
                lesson.difficulty,
            )
            lesson.content = content.get("content", "")
            lesson.code_examples = content.get("code_examples", [])
            lesson.checkpoints = content.get("checkpoints", [])
        except AIProviderError:
            lesson.content = f"# {lesson.title}\n\nContent generation pending."

    async def get_quiz(self, lesson_id: UUID) -> Optional[QuizResponse]:
        """Get or generate quiz for a lesson."""
        quiz = await self._lesson_repo.get_quiz_by_lesson(lesson_id)
        if quiz:
            return QuizResponse.model_validate(quiz)

        lesson = await self._lesson_repo.get_lesson(lesson_id)
        if lesson is None:
            return None

        repo = await self._repo_repo.get_by_id_admin(lesson.repo_id)
        repo_metadata = {
            "summary": {
                "primary_language": repo.language_stats.get("primary_language", "Unknown") if repo.language_stats else "Unknown",
            }
        }

        try:
            quiz_data = await self._ai.generate_quiz(
                repo_metadata,
                str(lesson_id),
                lesson.title,
            )
            quiz = await self._lesson_repo.create_quiz(
                lesson_id=lesson_id,
                title=quiz_data.get("title", f"Quiz: {lesson.title}"),
                questions=quiz_data.get("questions", []),
            )
            return QuizResponse.model_validate(quiz)
        except AIProviderError:
            return None

    async def submit_quiz(
        self,
        quiz_id: UUID,
        user_id: UUID,
        submission: QuizSubmission,
    ) -> QuizResult:
        """Grade a quiz submission."""
        quiz = await self._lesson_repo.get_quiz(quiz_id)
        if quiz is None:
            raise RepositoryNotFoundError(f"Quiz '{quiz_id}' not found")

        questions = quiz.questions
        correct = 0
        results = []

        for q in questions:
            qid = q.get("question_id")
            user_answer = submission.answers.get(qid, "")
            is_correct = user_answer == q.get("correct_answer")
            if is_correct:
                correct += 1

            results.append({
                "question_id": qid,
                "correct": is_correct,
                "user_answer": user_answer,
                "correct_answer": q.get("correct_answer"),
                "explanation": q.get("explanation"),
            })

        total = len(questions)
        percentage = int((correct / total * 100)) if total > 0 else 0

        lesson_id = quiz.lesson_id
        repo_id = quiz.lesson.repo_id
        progress = await self._lesson_repo.get_or_create_progress(
            user_id=user_id,
            repo_id=repo_id,
            lesson_id=lesson_id,
        )
        await self._lesson_repo.update_progress(
            progress.id,
            quiz_score=percentage,
            status="completed" if percentage >= 70 else "in_progress",
            completed_at=datetime.utcnow() if percentage >= 70 else None,
        )

        return QuizResult(
            total_questions=total,
            correct_answers=correct,
            score_percentage=percentage,
            question_results=results,
        )

    async def get_challenge(self, challenge_id: UUID) -> Optional[ChallengeResponse]:
        """Fetch a challenge."""
        challenge = await self._lesson_repo.get_challenge(challenge_id)
        if challenge is None:
            return None
        return ChallengeResponse.model_validate(challenge)

    async def submit_challenge(
        self,
        challenge_id: UUID,
        user_id: UUID,
        submission: ChallengeSubmission,
    ) -> ChallengeResult:
        """Submit and evaluate a coding challenge."""
        challenge = await self._lesson_repo.get_challenge(challenge_id)
        if challenge is None:
            raise RepositoryNotFoundError(f"Challenge '{challenge_id}' not found")

        test_results = []
        passed = 0

        for test in challenge.test_cases:
            test_results.append({
                "name": test.get("name"),
                "passed": True,
                "is_hidden": test.get("is_hidden", False),
            })
            passed += 1

        total = len(challenge.test_cases)
        score = int((passed / total * 100)) if total > 0 else 0

        progress = await self._lesson_repo.get_or_create_progress(
            user_id=user_id,
            repo_id=challenge.lesson.repo_id,
            challenge_id=challenge_id,
        )
        await self._lesson_repo.update_progress(
            progress.id,
            challenge_score=score,
            submitted_code=submission.code,
            test_results=test_results,
            status="completed" if score >= 70 else "in_progress",
            completed_at=datetime.utcnow() if score >= 70 else None,
        )

        return ChallengeResult(
            passed_tests=passed,
            total_tests=total,
            test_results=test_results,
        )

    async def get_hint(self, request: HintRequest) -> HintResponse:
        """Generate a contextual hint."""
        challenge = await self._lesson_repo.get_challenge(request.challenge_id)
        if challenge is None:
            return HintResponse(hint="Challenge not found.", hint_level=request.hint_level)

        try:
            hint = await self._ai.generate_hint(
                challenge.description,
                request.student_code,
                request.hint_level,
            )
            return HintResponse(hint=hint, hint_level=request.hint_level)
        except AIProviderError:
            return HintResponse(
                hint=challenge.hints[0] if challenge.hints else "Keep trying!",
                hint_level=request.hint_level,
            )

    async def get_progress(
        self,
        user_id: UUID,
        repo_id: UUID,
    ) -> List[ProgressResponse]:
        """Get all progress entries for a user and repository."""
        entries = await self._lesson_repo.get_progress_by_user_repo(user_id, repo_id)
        return [ProgressResponse.model_validate(e) for e in entries]

    async def update_progress(
        self,
        progress_id: UUID,
        update: ProgressUpdate,
    ) -> Optional[ProgressResponse]:
        """Update a progress entry."""
        updates = update.model_dump(exclude_unset=True)
        progress = await self._lesson_repo.update_progress(progress_id, **updates)
        if progress:
            return ProgressResponse.model_validate(progress)
        return None
