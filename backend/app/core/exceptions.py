"""
CodeLens - Custom Exceptions
Domain-specific exceptions for clean error handling across layers.
"""


class CodeLensException(Exception):
    """Base exception for all CodeLens domain errors."""
    pass


# ---------------------------------------------------------------------------
# Authentication & Authorization
# ---------------------------------------------------------------------------
class AuthenticationError(CodeLensException):
    """Raised when credentials are invalid or missing."""
    pass


class AuthorizationError(CodeLensException):
    """Raised when user lacks permission for an action."""
    pass


# ---------------------------------------------------------------------------
# User Domain
# ---------------------------------------------------------------------------
class UserNotFoundError(CodeLensException):
    """Raised when a requested user does not exist."""
    pass


class DuplicateEmailError(CodeLensException):
    """Raised when attempting to register with an existing email."""
    pass


# ---------------------------------------------------------------------------
# Repository Domain
# ---------------------------------------------------------------------------
class RepositoryNotFoundError(CodeLensException):
    """Raised when a repository snapshot is missing."""
    pass


class RepositoryAnalysisError(CodeLensException):
    """Raised when repo intelligence pipeline fails."""
    pass


# ---------------------------------------------------------------------------
# AI Domain
# ---------------------------------------------------------------------------
class AIProviderError(CodeLensException):
    """Raised when AI generation fails or provider is unavailable."""
    pass


# ---------------------------------------------------------------------------
# Sandbox Domain
# ---------------------------------------------------------------------------
class SandboxExecutionError(CodeLensException):
    """Raised when student code execution fails."""
    pass


class SandboxTimeoutError(CodeLensException):
    """Raised when code execution exceeds time limit."""
    pass
