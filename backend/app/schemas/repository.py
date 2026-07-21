"""
CodeLens - Repository Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl, ConfigDict


class RepositoryBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str] = None


class RepositoryCreate(RepositoryBase):
    source_url: HttpUrl = Field(...)


class RepositoryResponse(RepositoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    owner_id: UUID
    source_type: str
    source_url: Optional[str]
    status: str
    status_message: Optional[str]
    created_at: datetime
    updated_at: datetime