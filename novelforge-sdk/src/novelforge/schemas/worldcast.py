"""
WorldCast schema for story bible data.
"""

from typing import List, Optional, Dict
from pydantic import BaseModel, Field


class Character(BaseModel):
    """Character definition in the story bible."""

    id: str = Field(..., description="Unique character identifier (e.g., char_001)")
    name: str = Field(..., description="Character's full name")
    role: str = Field(..., description="Role in story (protagonist, antagonist, supporting, etc.)")
    age: Optional[int] = Field(None, description="Character's age", ge=0, le=200)
    occupation: str = Field(..., description="Character's profession or role in society")
    personality_traits: List[str] = Field(
        default_factory=list,
        description="Key personality traits",
        min_length=3,
        max_length=7,
    )
    goals: List[str] = Field(
        default_factory=list,
        description="What the character wants to achieve",
        min_length=1,
    )
    fears: List[str] = Field(
        default_factory=list,
        description="Character's fears and vulnerabilities",
        min_length=1,
    )
    physical_description: str = Field(..., description="Physical appearance and distinguishing features")
    backstory: str = Field(..., description="Character's background and history", min_length=100)
    arc_summary: str = Field(..., description="Expected character arc throughout the story")
    voice_notes: str = Field(..., description="Notes on how the character speaks and communicates")


class Location(BaseModel):
    """Setting/location definition in the story bible."""

    id: str = Field(..., description="Unique location identifier (e.g., loc_001)")
    name: str = Field(..., description="Location name")
    type: str = Field(..., description="Type (city, building, wilderness, planet, etc.)")
    description: str = Field(..., description="Detailed description of the location", min_length=100)
    atmosphere: str = Field(..., description="Mood and atmosphere of the location")
    key_features: List[str] = Field(
        default_factory=list,
        description="Notable features or landmarks",
        min_length=1,
    )
    significance: str = Field(..., description="Why this location matters to the story")


class TimelineEvent(BaseModel):
    """Single event in the story timeline."""

    id: str = Field(..., description="Unique event identifier")
    day: int = Field(..., description="Day number in story timeline", ge=1)
    time_of_day: str = Field(
        ...,
        description="Time of day (morning, afternoon, evening, night)",
    )
    event: str = Field(..., description="Brief description of what happens")
    chapter: int = Field(..., description="Chapter number", ge=1)
    scene: int = Field(..., description="Scene number within chapter", ge=1)
    characters_involved: List[str] = Field(
        default_factory=list,
        description="List of character IDs involved in this event",
    )


class WorldCast(BaseModel):
    """
    Complete story bible from WorldCastAgent.

    Contains all world-building information: characters, locations, timeline,
    world rules, and glossary.
    """

    characters: List[Character] = Field(
        default_factory=list,
        description="All major and supporting characters",
        min_length=2,
    )

    locations: List[Location] = Field(
        default_factory=list,
        description="All significant locations in the story",
        min_length=1,
    )

    timeline: List[TimelineEvent] = Field(
        default_factory=list,
        description="Chronological timeline of story events",
    )

    world_rules: List[str] = Field(
        default_factory=list,
        description="Rules governing the world (magic system, tech level, social norms, etc.)",
    )

    glossary: Dict[str, str] = Field(
        default_factory=dict,
        description="Terms and their definitions specific to this world",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "characters": [
                    {
                        "id": "char_001",
                        "name": "Captain Eva Rostova",
                        "role": "protagonist",
                        "age": 38,
                        "occupation": "Former military captain, now freelance cargo hauler",
                        "personality_traits": ["determined", "haunted", "pragmatic", "loyal"],
                        "goals": ["Regain her honor", "Protect the artifact"],
                        "fears": ["Failure", "Betrayal"],
                        "physical_description": "Tall, athletic build with short grey hair and a cybernetic left eye",
                        "backstory": "Dishonorably discharged after refusing an illegal order...",
                        "arc_summary": "From disgraced outcast to reluctant hero",
                        "voice_notes": "Direct, clipped speech. Military jargon when stressed.",
                    }
                ],
                "locations": [
                    {
                        "id": "loc_001",
                        "name": "The Drifter (starship)",
                        "type": "starship",
                        "description": "A battered cargo hauler, cramped and utilitarian...",
                        "atmosphere": "Claustrophobic, lived-in, showing signs of neglect",
                        "key_features": ["Hidden smuggling compartments", "Modified engines"],
                        "significance": "Eva's home and only possession",
                    }
                ],
                "timeline": [
                    {
                        "id": "evt_001",
                        "day": 1,
                        "time_of_day": "evening",
                        "event": "Eva encounters the smuggler's ship",
                        "chapter": 1,
                        "scene": 1,
                        "characters_involved": ["char_001", "char_002"],
                    }
                ],
                "world_rules": [
                    "FTL travel requires navigating through unstable wormholes",
                    "The artifact amplifies latent psychic abilities",
                ],
                "glossary": {
                    "Crimson Syndicate": "A powerful criminal organization spanning multiple systems",
                    "Altair Nebula": "A dangerous region of space where the story begins",
                },
            }
        }
