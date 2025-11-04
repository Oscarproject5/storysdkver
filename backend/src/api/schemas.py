"""
Pydantic schemas for API request/response validation.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ============================================================================
# User Schemas
# ============================================================================


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)


class UserCreate(UserBase):
    """Schema for creating a new user."""

    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """Schema for user responses."""

    id: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data."""

    user_id: Optional[int] = None


# ============================================================================
# Project Schemas
# ============================================================================


class ProjectCreate(BaseModel):
    """Schema for creating a new project."""

    user_prompt: str = Field(..., min_length=10, max_length=5000)
    title: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    style_config: Optional[dict] = None
    rubric_config: Optional[dict] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""

    title: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    style_config: Optional[dict] = None
    rubric_config: Optional[dict] = None


class ProjectResponse(BaseModel):
    """Schema for project responses."""

    id: int
    project_id: str
    user_id: int
    title: Optional[str]
    description: Optional[str]
    user_prompt: str
    status: str
    progress: float
    total_scenes: Optional[int]
    completed_scenes: int
    word_count: int
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ============================================================================
# Generation Request Schemas
# ============================================================================


class GenerateConceptRequest(BaseModel):
    """Request to generate a concept."""

    project_id: str
    user_prompt: str = Field(..., min_length=10, max_length=5000)
    style_config: Optional[dict] = None


class GenerateWorldcastRequest(BaseModel):
    """Request to generate a worldcast."""

    project_id: str


class GeneratePlotRequest(BaseModel):
    """Request to generate a plot."""

    project_id: str


class GenerateScenesRequest(BaseModel):
    """Request to generate scene plan."""

    project_id: str


class GenerateNovelRequest(BaseModel):
    """Request to generate a complete novel."""

    project_id: str
    max_scenes: Optional[int] = Field(None, ge=1, le=100)


# ============================================================================
# Artifact Schemas
# ============================================================================


class ArtifactResponse(BaseModel):
    """Schema for artifact responses."""

    id: int
    project_id: int
    key: str
    artifact_type: str
    content: dict | str
    version: int
    word_count: Optional[int]
    metadata: Optional[dict]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ============================================================================
# Event Schemas
# ============================================================================


class EventResponse(BaseModel):
    """Schema for event responses."""

    id: int
    project_id: int
    event_type: str
    message: str
    progress: Optional[float]
    metadata: Optional[dict]
    timestamp: datetime

    model_config = {"from_attributes": True}


# ============================================================================
# SSE Schemas
# ============================================================================


class SSEMessage(BaseModel):
    """Server-Sent Event message format."""

    type: str
    data: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    def to_sse(self) -> str:
        """Convert to SSE format."""
        return f"event: {self.type}\ndata: {self.model_dump_json()}\n\n"
