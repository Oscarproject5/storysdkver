"""
Plot schema for story structure data.
"""

from typing import List
from pydantic import BaseModel, Field


class PlotBeat(BaseModel):
    """Single story beat in the plot outline."""

    beat_number: int = Field(..., description="Sequential beat number", ge=1)
    act: int = Field(..., description="Act number (1, 2, or 3)", ge=1, le=3)
    description: str = Field(..., description="What happens in this beat", min_length=50)
    chapter: int = Field(..., description="Chapter number for this beat", ge=1)
    estimated_word_count: int = Field(
        ...,
        description="Estimated word count for this beat",
        ge=500,
        le=5000,
    )


class PlotOutline(BaseModel):
    """
    Full plot structure from PlotArchitect.

    Contains the complete story structure with acts, beats, and key plot points.
    """

    acts: int = Field(default=3, description="Number of acts (typically 3)", ge=1, le=5)

    total_chapters: int = Field(..., description="Total number of chapters", ge=1, le=100)

    beats: List[PlotBeat] = Field(
        default_factory=list,
        description="All plot beats in chronological order",
        min_length=8,
    )

    opening_hook: str = Field(..., description="The opening hook that draws readers in", min_length=50)

    midpoint_twist: str = Field(
        ...,
        description="Major twist or revelation at the story midpoint",
        min_length=50,
    )

    climax: str = Field(..., description="The story's climactic moment", min_length=50)

    resolution: str = Field(..., description="How the story concludes", min_length=50)

    class Config:
        json_schema_extra = {
            "example": {
                "acts": 3,
                "total_chapters": 20,
                "beats": [
                    {
                        "beat_number": 1,
                        "act": 1,
                        "description": "Eva is intercepted by the Crimson Syndicate and offered a deal",
                        "chapter": 1,
                        "estimated_word_count": 3000,
                    }
                ],
                "opening_hook": "A disgraced captain receives a mysterious offer that could restore her reputation—or destroy her completely.",
                "midpoint_twist": "The artifact reveals that Eva's memories have been manipulated by the Empire.",
                "climax": "Eva must choose between destroying the artifact or using it to expose the Empire's conspiracy.",
                "resolution": "Eva destroys the artifact, exposing the truth and beginning her path to redemption.",
            }
        }
