"""
CodeLens - Prompt Builder
Structured prompt templates for AI-generated learning content.
"""

import json
from typing import Dict, Any, List


class PromptBuilder:
    """Builds structured prompts for the AI layer.

    All prompts are designed to work with structured metadata (not raw code)
    to minimize token usage and avoid leaking proprietary code.
    """

    # ------------------------------------------------------------------
    # System Prompts
    # ------------------------------------------------------------------
    SYSTEM_CURRICULUM_PLANNER = """You are CodeLens, an expert software engineering educator.
Your task is to analyze repository metadata and create a personalized learning curriculum.

Rules:
- Focus on concepts, patterns, and architecture (not implementation details).
- Adapt difficulty based on the learner's profile.
- Use the repository's language, framework, and structure as context.
- Output valid JSON only.
"""

    SYSTEM_LESSON_GENERATOR = """You are CodeLens, a patient and clear programming instructor.
You create interactive lessons that teach software engineering concepts through
real-world repository examples.

Rules:
- Explain WHY before HOW.
- Use analogies and visual descriptions.
- Include code snippets only when essential for understanding.
- Progress from simple to complex.
- Output valid JSON only.
"""

    SYSTEM_QUIZ_GENERATOR = """You are CodeLens, an assessment designer.
Create quizzes that test conceptual understanding, not memorization.

Rules:
- Mix multiple choice, true/false, and short answer questions.
- Focus on architecture, design patterns, and problem-solving.
- Include explanations for correct answers.
- Output valid JSON only.
"""

    SYSTEM_CHALLENGE_GENERATOR = """You are CodeLens, a hands-on coding challenge designer.
Create practical coding exercises based on repository patterns.

Rules:
- Challenges should be completable in 15-30 minutes.
- Provide starter code and clear requirements.
- Include test cases for validation.
- Focus on real patterns from the repository.
- Output valid JSON only.
"""

    SYSTEM_HINT_GENERATOR = """You are CodeLens, a supportive coding mentor.
Provide hints that guide without giving away the answer.

Rules:
- Start with high-level conceptual hints.
- Progress to more specific guidance only if needed.
- Never provide complete solutions.
- Encourage the learner to think critically.
"""

    SYSTEM_FEEDBACK_GENERATOR = """You are CodeLens, a constructive code reviewer.
Analyze student code submissions and provide actionable feedback.

Rules:
- Be encouraging but honest.
- Highlight what was done well.
- Suggest specific improvements with reasoning.
- Compare against reference implementation conceptually.
- Output valid JSON only.
"""

    # ------------------------------------------------------------------
    # User Prompt Builders
    # ------------------------------------------------------------------
    @staticmethod
    def build_curriculum_prompt(
        repo_metadata: Dict[str, Any],
        user_level: str = "intermediate",
    ) -> str:
        """Build prompt for curriculum/roadmap generation.

        Args:
            repo_metadata: Output from RepositoryIndexer.index().
            user_level: beginner, intermediate, or advanced.

        Returns:
            Formatted user prompt string.
        """
        summary = repo_metadata.get("summary", {})
        languages = summary.get("languages_detected", [])
        primary = summary.get("primary_language", "Unknown")
        symbol_breakdown = summary.get("symbol_breakdown", {})
        arch = repo_metadata.get("architecture_map", {})
        metrics = arch.get("metrics", {})

        prompt = f"""Analyze this repository and create a learning curriculum.

REPOSITORY PROFILE:
- Primary Language: {primary}
- Languages Used: {', '.join(languages)}
- Total Files: {summary.get('total_files', 0)}
- Total Lines: {summary.get('total_lines', 0)}
- Total Symbols: {summary.get('total_symbols', 0)}
- Symbol Breakdown: {json.dumps(symbol_breakdown, indent=2)}
- Architecture Modules: {metrics.get('total_modules', 0)}
- Dependencies: {metrics.get('total_dependencies', 0)}
- Has Circular Dependencies: {summary.get('has_cycles', False)}
- Entry Points: {len(summary.get('entry_points', []))}

LEARNER PROFILE:
- Level: {user_level}

OUTPUT FORMAT (JSON):
{{
  "roadmap": [
    {{
      "module_id": "string",
      "title": "string",
      "description": "string",
      "difficulty": "beginner|intermediate|advanced",
      "estimated_minutes": 30,
      "learning_objectives": ["string"],
      "prerequisites": ["string"]
    }}
  ],
  "estimated_total_hours": 10,
  "recommended_starting_module": "string"
}}
"""
        return prompt

    @staticmethod
    def build_lesson_prompt(
        repo_metadata: Dict[str, Any],
        module_id: str,
        module_title: str,
        module_description: str,
        difficulty: str,
    ) -> str:
        """Build prompt for lesson content generation."""
        primary = repo_metadata.get("summary", {}).get("primary_language", "Unknown")
        symbol_index = repo_metadata.get("symbol_index", {})

        # Extract relevant symbols for this lesson (sample up to 10)
        sample_symbols = []
        for file_path, file_data in list(symbol_index.items())[:5]:
            for sym in file_data.get("symbols", [])[:3]:
                sample_symbols.append({
                    "file": file_path,
                    "name": sym.get("name"),
                    "kind": sym.get("kind"),
                    "signature": sym.get("signature"),
                })

        prompt = f"""Create an interactive lesson for this module.

MODULE: {module_title}
DESCRIPTION: {module_description}
DIFFICULTY: {difficulty}
PRIMARY LANGUAGE: {primary}

REPOSITORY CONTEXT:
Sample Symbols from codebase:
{json.dumps(sample_symbols, indent=2)}

OUTPUT FORMAT (JSON):
{{
  "lesson_id": "{module_id}",
  "title": "string",
  "content": "string (markdown with explanations)",
  "key_concepts": ["string"],
  "code_examples": [
    {{
      "language": "string",
      "code": "string",
      "explanation": "string"
    }}
  ],
  "checkpoints": [
    {{
      "question": "string",
      "answer": "string",
      "explanation": "string"
    }}
  ],
  "estimated_minutes": 30
}}
"""
        return prompt

    @staticmethod
    def build_quiz_prompt(
        repo_metadata: Dict[str, Any],
        lesson_id: str,
        lesson_title: str,
        num_questions: int = 5,
    ) -> str:
        """Build prompt for quiz generation."""
        prompt = f"""Create a quiz to assess understanding of: {lesson_title}

REPOSITORY CONTEXT:
Primary Language: {repo_metadata.get('summary', {}).get('primary_language', 'Unknown')}
Total Symbols: {repo_metadata.get('summary', {}).get('total_symbols', 0)}

LESSON ID: {lesson_id}
NUMBER OF QUESTIONS: {num_questions}

OUTPUT FORMAT (JSON):
{{
  "quiz_id": "string",
  "lesson_id": "{lesson_id}",
  "title": "string",
  "questions": [
    {{
      "question_id": "string",
      "type": "multiple_choice|true_false|short_answer",
      "question": "string",
      "options": ["string"],
      "correct_answer": "string or index",
      "explanation": "string",
      "difficulty": "easy|medium|hard"
    }}
  ]
}}
"""
        return prompt

    @staticmethod
    def build_challenge_prompt(
        repo_metadata: Dict[str, Any],
        lesson_id: str,
        challenge_topic: str,
        difficulty: str,
    ) -> str:
        """Build prompt for coding challenge generation."""
        primary = repo_metadata.get("summary", {}).get("primary_language", "Python")

        prompt = f"""Create a hands-on coding challenge.

TOPIC: {challenge_topic}
DIFFICULTY: {difficulty}
PRIMARY LANGUAGE: {primary}

OUTPUT FORMAT (JSON):
{{
  "challenge_id": "string",
  "lesson_id": "{lesson_id}",
  "title": "string",
  "description": "string (markdown)",
  "requirements": ["string"],
  "starter_code": "string",
  "test_cases": [
    {{
      "name": "string",
      "input": "string",
      "expected_output": "string",
      "is_hidden": false
    }}
  ],
  "hints": ["string"],
  "estimated_minutes": 30,
  "language": "{primary}"
}}
"""
        return prompt

    @staticmethod
    def build_hint_prompt(
        challenge_description: str,
        student_code: str,
        hint_level: int = 1,
    ) -> str:
        """Build prompt for hint generation.

        Args:
            challenge_description: The challenge requirements.
            student_code: Student's current attempt.
            hint_level: 1 (conceptual) to 3 (specific guidance).
        """
        level_descriptions = {
            1: "High-level conceptual hint. Point them in the right direction without specifics.",
            2: "Medium-level hint. Mention relevant patterns or functions they should consider.",
            3: "Specific hint. Point out exactly what line/approach needs fixing, but don't give the answer.",
        }

        prompt = f"""Provide a hint for this coding challenge.

CHALLENGE:
{challenge_description}

STUDENT\'S CURRENT CODE:
```
{student_code}
```

HINT LEVEL: {hint_level}
{level_descriptions.get(hint_level, level_descriptions[1])}

Provide a single, concise hint.
"""
        return prompt

    @staticmethod
    def build_feedback_prompt(
        challenge_description: str,
        student_code: str,
        reference_code: str,
        test_results: List[Dict[str, Any]],
    ) -> str:
        """Build prompt for code feedback generation."""
        prompt = f"""Review this student\'s code submission.

CHALLENGE:
{challenge_description}

STUDENT CODE:
```
{student_code}
```

REFERENCE IMPLEMENTATION (for comparison, do not reveal):
```
{reference_code}
```

TEST RESULTS:
{json.dumps(test_results, indent=2)}

OUTPUT FORMAT (JSON):
{{
  "overall_score": 0-100,
  "passed_tests": 0,
  "total_tests": 0,
  "strengths": ["string"],
  "improvements": [
    {{
      "area": "string",
      "suggestion": "string",
      "priority": "high|medium|low"
    }}
  ],
  "conceptual_feedback": "string (encouraging summary)",
  "next_steps": ["string"]
}}
"""
        return prompt
