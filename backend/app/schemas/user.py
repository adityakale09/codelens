"""
CodeLens - User Schemas
Pydantic v2 models for user request/response validation.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------
class UserBase(BaseModel):
    """Shared user fields."""
    email: EmailStr = Field(..., description="User\'s email address")
    full_name: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Display name",
    )


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------
class UserCreate(UserBase):
    """Schema for user registration.

    Requires email, password, and optional full name.
    Password is validated for minimum strength.
    """
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Plain password. Must be >= 8 characters.",
    )


class UserUpdate(BaseModel):
    """Schema for updating user profile.

    All fields optional to support PATCH semantics.
    """
    model_config = ConfigDict(extra="ignore")

    email: Optional[EmailStr] = Field(default=None, description="New email address")
    full_name: Optional[str] = Field(
        default=None,
        max_length=255,
        description="New display name",
    )
    password: Optional[str] = Field(
        default=None,
        min_length=8,
        max_length=128,
        description="New password. Must be >= 8 characters.",
    )


class UserLogin(BaseModel):
    """Schema for login requests."""
    email: EmailStr = Field(..., description="Registered email address")
    password: str = Field(..., min_length=1, description="Account password")


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------
class UserResponse(UserBase):
    """Public user representation.

    Returned by all user-facing endpoints. NEVER includes password.
    """
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique user identifier")
    is_active: bool = Field(..., description="Account status")
    is_superuser: bool = Field(..., description="Admin flag")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


# ---------------------------------------------------------------------------
# Internal Schemas
# ---------------------------------------------------------------------------
class UserInDB(UserBase):
    """Internal user representation including hashed password.

    Used by repositories and services. Never exposed via API.
    """
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    hashed_password: str = Field(..., description="Bcrypt password hash")
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Token Schemas
# ---------------------------------------------------------------------------
class Token(BaseModel):
    """JWT token response after successful login."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiry in seconds")


class TokenData(BaseModel):
    """Decoded token payload for dependency injection."""
    user_id: Optional[UUID] = Field(default=None, description="Authenticated user ID")
