"""
CodeLens - Repository Model
ORM model for uploaded code repositories and their analysis state.
"""

import enum
import uuid
from datetime import datetime
from typing import Optional, Dict, Any, List

from sqlalchemy import String, ForeignKey, Text, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import TimestampMixin


class RepositoryStatus(str, enum.Enum):
    """Analysis pipeline states."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


class Repository(Base, TimestampMixin):
    """A code repository uploaded for learning path generation."""

    __tablename__ = "repositories"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="github",
    )
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    local_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    status: Mapped[RepositoryStatus] = mapped_column(
        Enum(RepositoryStatus),
        default=RepositoryStatus.PENDING,
        nullable=False,
    )
    status_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    language_stats: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    architecture_map: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    symbol_index: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="repositories")
    lessons: Mapped[List["Lesson"]] = relationship("Lesson", back_populates="repository", cascade="all, delete-orphan")
    progress_entries: Mapped[List["Progress"]] = relationship("Progress", back_populates="repository", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Repository id={self.id} name={self.name} status={self.status.value}>"
