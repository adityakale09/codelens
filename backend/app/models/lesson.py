"""
CodeLens - Lesson Model
ORM model for AI-generated learning lessons.
"""

import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import String, Text, ForeignKey, Integer, JSON, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import TimestampMixin


class Lesson(Base, TimestampMixin):
    """A learning lesson generated from repository analysis."""

    __tablename__ = "lessons"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    repo_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Curriculum module identifier",
    )

    # Content
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="intermediate",
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=30,
    )

    # Structured data
    key_concepts: Mapped[Optional[List[str]]] = mapped_column(
        JSON,
        nullable=True,
    )
    code_examples: Mapped[Optional[List[dict]]] = mapped_column(
        JSON,
        nullable=True,
    )
    checkpoints: Mapped[Optional[List[dict]]] = mapped_column(
        JSON,
        nullable=True,
    )

    # Ordering
    order_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    # Relationships
    repository: Mapped["Repository"] = relationship("Repository", back_populates="lessons")
    quizzes: Mapped[List["Quiz"]] = relationship("Quiz", back_populates="lesson", cascade="all, delete-orphan")
    challenges: Mapped[List["Challenge"]] = relationship("Challenge", back_populates="lesson", cascade="all, delete-orphan")
    progress_entries: Mapped[List["Progress"]] = relationship("Progress", back_populates="lesson", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Lesson id={self.id} title={self.title} repo={self.repo_id}>"
