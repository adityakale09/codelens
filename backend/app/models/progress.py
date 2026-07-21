"""
CodeLens - Progress Model
ORM model for tracking user learning progress.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, ForeignKey, Integer, DateTime, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import TimestampMixin


class Progress(Base, TimestampMixin):
    """Tracks a user\'s progress through lessons and challenges."""

    __tablename__ = "progress"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repo_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lesson_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=True,
    )
    challenge_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("challenges.id", ondelete="CASCADE"),
        nullable=True,
    )

    # Status
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="not_started",
        comment="not_started|in_progress|completed|failed",
    )

    # Scores
    quiz_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    challenge_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Student code submission
    submitted_code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    test_results: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Timestamps
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # AI feedback
    ai_feedback: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="progress_entries")
    repository: Mapped["Repository"] = relationship("Repository", back_populates="progress_entries")
    lesson: Mapped[Optional["Lesson"]] = relationship("Lesson", back_populates="progress_entries")
    challenge: Mapped[Optional["Challenge"]] = relationship("Challenge", back_populates="progress_entries")

    def __repr__(self) -> str:
        return f"<Progress user={self.user_id} lesson={self.lesson_id} status={self.status}>"
