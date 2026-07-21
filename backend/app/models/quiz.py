"""
CodeLens - Quiz Model
ORM model for lesson quizzes.
"""

import uuid
from typing import Optional, List

from sqlalchemy import String, Text, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import TimestampMixin


class Quiz(Base, TimestampMixin):
    """A quiz associated with a lesson."""

    __tablename__ = "quizzes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    questions: Mapped[List[dict]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    # Relationships
    lesson: Mapped["Lesson"] = relationship("Lesson", back_populates="quizzes")

    def __repr__(self) -> str:
        return f"<Quiz id={self.id} lesson={self.lesson_id}>"
