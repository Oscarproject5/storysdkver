"""
Progress event schemas for streaming updates.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Types of progress events emitted during novel generation."""

    STAGE_START = "stage_start"
    STAGE_COMPLETE = "stage_complete"
    AGENT_START = "agent_start"
    AGENT_PROGRESS = "agent_progress"
    AGENT_COMPLETE = "agent_complete"
    SCENE_START = "scene_start"
    SCENE_COMPLETE = "scene_complete"
    REVISION_START = "revision_start"
    ARTIFACT_CREATED = "artifact_created"
    ARTIFACT_UPDATED = "artifact_updated"
    ERROR = "error"
    COMPLETE = "complete"


class ProgressEvent(BaseModel):
    """
    Progress event emitted during novel generation.

    These events are streamed to track the progress of the generation process
    and provide real-time feedback to users or backend systems.
    """

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    project_id: Optional[str] = None
    type: EventType
    stage: Optional[str] = None
    agent: Optional[str] = None
    scene_id: Optional[str] = None
    message: str
    progress: Optional[float] = Field(None, ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "timestamp": "2025-11-03T10:00:00Z",
                    "project_id": "proj_123",
                    "type": "agent_start",
                    "agent": "concept-agent",
                    "message": "Starting concept generation...",
                    "progress": 0.0,
                },
                {
                    "timestamp": "2025-11-03T10:01:00Z",
                    "type": "agent_progress",
                    "agent": "draft-agent",
                    "scene_id": "scene_001_001",
                    "message": "Writing scene 1/15",
                    "progress": 0.067,
                },
                {
                    "timestamp": "2025-11-03T10:05:00Z",
                    "type": "scene_complete",
                    "scene_id": "scene_001_001",
                    "message": "Scene complete",
                    "metadata": {"score": 82, "word_count": 1200},
                },
            ]
        }
