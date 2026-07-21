"""
CodeLens - Learning Schemas
Pydantic models for lessons, quizzes, challenges, and progress.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ---------------------------------------------------------------------------
# Lesson Schemas
# ---------------------------------------------------------------------------
class CodeExample(BaseModel):
    """A code example within a lesson."""
    language: str
    code: str
    explanation: str


class Checkpoint(BaseModel):
    """An interactive checkpoint/question within a lesson."""
    question: str
    answer: str
    explanation: str


class LessonBase(BaseModel):
    """Shared lesson fields."""
    title: str = Field(..., max_length=255)
    description: Optional[str] = None
    difficulty: str = Field(default="intermediate")
    content: str = Field(..., description="Lesson content in markdown")
    estimated_minutes: int = Field(default=30)
    order_index: int = Field(default=0)


class LessonCreate(LessonBase):
    """Schema for creating a lesson (AI-generated)."""
    repo_id: UUID
    module_id: str
    key_concepts: Optional[List[str]] = None
    code_examples: Optional[List[CodeExample]] = None
    checkpoints: Optional[List[Checkpoint]] = None


class LessonResponse(LessonBase):
    """Public lesson representation."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    repo_id: UUID
    module_id: str
    key_concepts: Optional[List[str]]
    code_examples: Optional[List[CodeExample]]
    checkpoints: Optional[List[Checkpoint]]
    created_at: datetime
    updated_at: datetime


class LessonListItem(BaseModel):
    """Lightweight lesson for listing."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: Optional[str]
    difficulty: str
    estimated_minutes: int
    order_index: int
    status: Optional[str] = None  # Populated from progress


# ---------------------------------------------------------------------------
# Quiz Schemas
# ---------------------------------------------------------------------------
class Question(BaseModel):
    """A single quiz question."""
    question_id: str
    type: str = Field(..., pattern="^(multiple_choice|true_false|short_answer)$")
    question: str
    options: Optional[List[str]] = None
    correct_answer: str
    explanation: str
    difficulty: str = Field(default="medium")


class QuizBase(BaseModel):
    """Shared quiz fields."""
    title: str = Field(..., max_length=255)


class QuizCreate(QuizBase):
    """Schema for creating a quiz."""
    lesson_id: UUID
    questions: List[Question]


class QuizResponse(QuizBase):
    """Public quiz representation."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID
    questions: List[Question]
    created_at: datetime


class QuizSubmission(BaseModel):
    """Schema for submitting quiz answers."""
    answers: Dict[str, str] = Field(..., description="question_id -> answer mapping")


class QuizResult(BaseModel):
    """Result of a quiz submission."""
    total_questions: int
    correct_answers: int
    score_percentage: int
    question_results: List[Dict[str, Any]]


# ---------------------------------------------------------------------------
# Challenge Schemas
# ---------------------------------------------------------------------------
class TestCase(BaseModel):
    """A test case for a coding challenge."""
    name: str
    input: str
    expected_output: str
    is_hidden: bool = False


class ChallengeBase(BaseModel):
    """Shared challenge fields."""
    title: str = Field(..., max_length=255)
    description: str
    language: str
    difficulty: str = Field(default="intermediate")
    estimated_minutes: int = Field(default=30)


class ChallengeCreate(ChallengeBase):
    """Schema for creating a challenge."""
    lesson_id: UUID
    requirements: List[str]
    starter_code: str
    test_cases: List[TestCase]
    hints: List[str]
    reference_code: Optional[str] = None


class ChallengeResponse(ChallengeBase):
    """Public challenge representation (excludes reference_code)."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID
    requirements: List[str]
    starter_code: str
    test_cases: List[TestCase]
    hints: List[str]
    created_at: datetime


class ChallengeSubmission(BaseModel):
    """Schema for submitting challenge code."""
    code: str = Field(..., description="Student's code submission")


class ChallengeResult(BaseModel):
    """Result of a challenge submission."""
    passed_tests: int
    total_tests: int
    test_results: List[Dict[str, Any]]
    execution_time_ms: Optional[float] = None
    feedback: Optional[str] = None


# ---------------------------------------------------------------------------
# Progress Schemas
# ---------------------------------------------------------------------------
class ProgressBase(BaseModel):
    """Shared progress fields."""
    status: str = Field(default="not_started", pattern="^(not_started|in_progress|completed|failed)$")


class ProgressUpdate(BaseModel):
    """Schema for updating progress."""
    status: Optional[str] = Field(default=None, pattern="^(not_started|in_progress|completed|failed)$")
    quiz_score: Optional[int] = None
    challenge_score: Optional[int] = None
    submitted_code: Optional[str] = None
    test_results: Optional[List[dict]] = None
    ai_feedback: Optional[Dict[str, Any]] = None


class ProgressResponse(BaseModel):
    """Public progress representation."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    repo_id: UUID
    lesson_id: Optional[UUID]
    challenge_id: Optional[UUID]
    status: str
    quiz_score: Optional[int]
    challenge_score: Optional[int]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class RoadmapResponse(BaseModel):
    """Learning roadmap for a repository."""
    repo_id: UUID
    repo_name: str
    primary_language: str
    estimated_total_hours: int
    modules: List[Dict[str, Any]]
    user_progress: Dict[str, Any]


class HintRequest(BaseModel):
    """Request a hint for a challenge."""
    challenge_id: UUID
    student_code: str
    hint_level: int = Field(default=1, ge=1, le=3)


class HintResponse(BaseModel):
    """Hint response."""
    hint: str
    hint_level: int
