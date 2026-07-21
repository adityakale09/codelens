"""CodeLens ORM models.

Importing this package loads every mapped class so SQLAlchemy can
resolve string-based relationships before the first query.
"""

from app.models.challenge import Challenge
from app.models.lesson import Lesson
from app.models.progress import Progress
from app.models.quiz import Quiz
from app.models.repository import Repository
from app.models.user import TimestampMixin, User

__all__ = [
	"Challenge",
	"Lesson",
	"Progress",
	"Quiz",
	"Repository",
	"TimestampMixin",
	"User",
]
