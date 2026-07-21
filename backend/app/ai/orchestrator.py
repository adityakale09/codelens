"""
CodeLens - AI Orchestrator
High-level service that coordinates AI generation for learning content.
"""

import json
from typing import Dict, Any, List, Optional

from app.ai.openai import OpenAIProvider
from app.ai.prompts import PromptBuilder
from app.ai.provider import AIProvider, GenerationConfig
from app.core.config import settings
from app.core.exceptions import AIProviderError


class AIOrchestrator:
    """Orchestrates AI-generated learning content.

    This is the main interface between the application and the AI layer.
    It handles prompt construction, provider selection, response parsing,
    and error recovery.
    """

    def __init__(self, provider: Optional[AIProvider] = None) -> None:
        """Initialize with an AI provider.

        Args:
            provider: AIProvider instance. Defaults to OpenAIProvider.
        """
        self._provider = provider or OpenAIProvider()
        self._prompt_builder = PromptBuilder()

    # ------------------------------------------------------------------
    # Curriculum Generation
    # ------------------------------------------------------------------
    async def generate_curriculum(
        self,
        repo_metadata: Dict[str, Any],
        user_level: str = "intermediate",
    ) -> Dict[str, Any]:
        """Generate a learning roadmap from repository metadata.

        Args:
            repo_metadata: Structured output from RepositoryIndexer.
            user_level: beginner, intermediate, or advanced.

        Returns:
            Parsed curriculum JSON with modules and metadata.
        """
        system = PromptBuilder.SYSTEM_CURRICULUM_PLANNER
        user = PromptBuilder.build_curriculum_prompt(repo_metadata, user_level)

        config = GenerationConfig(
            response_format={"type": "json_object"},
            max_tokens=4096,
        )

        result = await self._provider.generate(system, user, config)
        return self._parse_json_response(result.content)

    # ------------------------------------------------------------------
    # Lesson Generation
    # ------------------------------------------------------------------
    async def generate_lesson(
        self,
        repo_metadata: Dict[str, Any],
        module_id: str,
        module_title: str,
        module_description: str,
        difficulty: str,
    ) -> Dict[str, Any]:
        """Generate an interactive lesson.

        Args:
            repo_metadata: Repository analysis results.
            module_id: Unique module identifier.
            module_title: Lesson title.
            module_description: Lesson overview.
            difficulty: beginner, intermediate, or advanced.

        Returns:
            Parsed lesson JSON with content, examples, and checkpoints.
        """
        system = PromptBuilder.SYSTEM_LESSON_GENERATOR
        user = PromptBuilder.build_lesson_prompt(
            repo_metadata, module_id, module_title, module_description, difficulty
        )

        config = GenerationConfig(
            response_format={"type": "json_object"},
            max_tokens=4096,
        )

        result = await self._provider.generate(system, user, config)
        return self._parse_json_response(result.content)

    # ------------------------------------------------------------------
    # Quiz Generation
    # ------------------------------------------------------------------
    async def generate_quiz(
        self,
        repo_metadata: Dict[str, Any],
        lesson_id: str,
        lesson_title: str,
        num_questions: int = 5,
    ) -> Dict[str, Any]:
        """Generate a quiz for a lesson.

        Args:
            repo_metadata: Repository analysis results.
            lesson_id: Associated lesson ID.
            lesson_title: Lesson title for context.
            num_questions: Number of questions to generate.

        Returns:
            Parsed quiz JSON with questions and answers.
        """
        system = PromptBuilder.SYSTEM_QUIZ_GENERATOR
        user = PromptBuilder.build_quiz_prompt(
            repo_metadata, lesson_id, lesson_title, num_questions
        )

        config = GenerationConfig(
            response_format={"type": "json_object"},
            max_tokens=2048,
        )

        result = await self._provider.generate(system, user, config)
        return self._parse_json_response(result.content)

    # ------------------------------------------------------------------
    # Challenge Generation
    # ------------------------------------------------------------------
    async def generate_challenge(
        self,
        repo_metadata: Dict[str, Any],
        lesson_id: str,
        challenge_topic: str,
        difficulty: str,
    ) -> Dict[str, Any]:
        """Generate a hands-on coding challenge.

        Args:
            repo_metadata: Repository analysis results.
            lesson_id: Associated lesson ID.
            challenge_topic: What the challenge should cover.
            difficulty: beginner, intermediate, or advanced.

        Returns:
            Parsed challenge JSON with starter code and tests.
        """
        system = PromptBuilder.SYSTEM_CHALLENGE_GENERATOR
        user = PromptBuilder.build_challenge_prompt(
            repo_metadata, lesson_id, challenge_topic, difficulty
        )

        config = GenerationConfig(
            response_format={"type": "json_object"},
            max_tokens=4096,
        )

        result = await self._provider.generate(system, user, config)
        return self._parse_json_response(result.content)

    # ------------------------------------------------------------------
    # Hint Generation
    # ------------------------------------------------------------------
    async def generate_hint(
        self,
        challenge_description: str,
        student_code: str,
        hint_level: int = 1,
    ) -> str:
        """Generate a contextual hint for a stuck student.

        Args:
            challenge_description: The challenge requirements.
            student_code: Student's current code attempt.
            hint_level: 1 (conceptual) to 3 (specific).

        Returns:
            Hint text string.
        """
        system = PromptBuilder.SYSTEM_HINT_GENERATOR
        user = PromptBuilder.build_hint_prompt(
            challenge_description, student_code, hint_level
        )

        config = GenerationConfig(max_tokens=512)
        result = await self._provider.generate(system, user, config)
        return result.content.strip()

    # ------------------------------------------------------------------
    # Feedback Generation
    # ------------------------------------------------------------------
    async def generate_feedback(
        self,
        challenge_description: str,
        student_code: str,
        reference_code: str,
        test_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate structured feedback on a code submission.

        Args:
            challenge_description: The challenge requirements.
            student_code: Student's submitted code.
            reference_code: Reference implementation (for comparison).
            test_results: List of test case results.

        Returns:
            Parsed feedback JSON with scores and suggestions.
        """
        system = PromptBuilder.SYSTEM_FEEDBACK_GENERATOR
        user = PromptBuilder.build_feedback_prompt(
            challenge_description, student_code, reference_code, test_results
        )

        config = GenerationConfig(
            response_format={"type": "json_object"},
            max_tokens=2048,
        )

        result = await self._provider.generate(system, user, config)
        return self._parse_json_response(result.content)

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------
    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        """Parse and validate JSON from AI response.

        Args:
            content: Raw string from AI (should be JSON).

        Returns:
            Parsed dict.

        Raises:
            AIProviderError: If content is not valid JSON.
        """
        try:
            # Sometimes models wrap JSON in markdown code blocks
            cleaned = content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except json.JSONDecodeError as exc:
            raise AIProviderError(f"Failed to parse AI response as JSON: {exc}") from exc
