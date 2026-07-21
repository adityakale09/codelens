"""
CodeLens - Challenge Model
ORM model for hands-on coding challenges.
"""

import uuid
from typing import Optional, List

from sqlalchemy import String, Text, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import TimestampMixin


class Challenge(Base, TimestampMixin):
    """A coding challenge associated with a lesson."""

    __tablename__ = "challenges"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    starter_code: Mapped[str] = mapped_column(Text, nullable=False)
    test_cases: Mapped[List[dict]] = mapped_column(JSON, nullable=False, default=list)
    hints: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    language: Mapped[str] = mapped_column(String(50), nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False, default="intermediate")

    # Reference implementation (for comparison, not shown to students)
    reference_code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    lesson: Mapped["Lesson"] = relationship("Lesson", back_populates="challenges")
    progress_entries: Mapped[List["Progress"]] = relationship("Progress", back_populates="challenge", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Challenge id={self.id} title={self.title}>"
