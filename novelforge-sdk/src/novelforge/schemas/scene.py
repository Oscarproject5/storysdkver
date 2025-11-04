"""
Scene schema for scene planning data.
"""

from typing import List
from pydantic import BaseModel, Field


class SceneCard(BaseModel):
    """
    Detailed scene specification from ScenePlanner.

    Contains all information needed to write a scene.
    """

    scene_id: str = Field(..., description="Unique scene identifier (e.g., scene_001_001)")

    chapter: int = Field(..., description="Chapter number", ge=1)

    scene_number: int = Field(..., description="Scene number within chapter", ge=1)

    pov_character_id: str = Field(..., description="Character ID for POV")

    location_id: str = Field(..., description="Location ID where scene takes place")

    time_of_day: str = Field(
        ...,
        description="Time of day (morning, afternoon, evening, night)",
    )

    day: int = Field(..., description="Day number in story timeline", ge=1)

    goal: str = Field(..., description="What the POV character wants in this scene", min_length=30)

    conflict: str = Field(..., description="What stands in their way", min_length=30)

    outcome: str = Field(..., description="What happens as a result", min_length=30)

    mood: str = Field(..., description="Emotional atmosphere of the scene")

    characters_present: List[str] = Field(
        default_factory=list,
        description="Character IDs present in this scene",
        min_length=1,
    )

    key_props: List[str] = Field(
        default_factory=list,
        description="Important objects or items in the scene",
    )

    beats: List[str] = Field(
        default_factory=list,
        description="Micro-beats within the scene (step-by-step progression)",
        min_length=3,
        max_length=8,
    )

    class Config:
        json_schema_extra = {
            "example": {
                "scene_id": "scene_001_001",
                "chapter": 1,
                "scene_number": 1,
                "pov_character_id": "char_001",
                "location_id": "loc_001",
                "time_of_day": "evening",
                "day": 1,
                "goal": "Eva wants to escape the Crimson Syndicate's ambush",
                "conflict": "Her ship is outgunned and surrounded",
                "outcome": "She reluctantly accepts the Syndicate's offer to survive",
                "mood": "Tense, desperate, claustrophobic",
                "characters_present": ["char_001", "char_002"],
                "key_props": ["The Drifter", "Syndicate warship", "Comms device"],
                "beats": [
                    "Eva realizes she's been followed",
                    "Syndicate ships materialize from the nebula",
                    "Zylar makes his offer over comms",
                    "Eva weighs her limited options",
                    "She grudgingly accepts",
                ],
            }
        }


class ScenePlan(BaseModel):
    """Collection of scene cards from ScenePlanner."""

    scenes: List[SceneCard] = Field(
        default_factory=list,
        description="All scene cards for the novel",
        min_length=10,
    )

    total_scenes: int = Field(..., description="Total number of scenes", ge=10)

    estimated_total_words: int = Field(
        ...,
        description="Estimated total word count for all scenes",
        ge=50000,
    )
