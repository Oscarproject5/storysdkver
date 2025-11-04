"""
Configuration schemas for NovelForge SDK.
"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field


class StyleConfig(BaseModel):
    """
    Narrative style configuration.

    Defines the writing style, constraints, and quality parameters for novel generation.
    """

    # Narrative style
    pov: Literal["first_person", "third_person_limited", "third_person_omniscient"] = Field(
        default="third_person_limited",
        description="Point of view for narration",
    )
    tense: Literal["past", "present"] = Field(
        default="past",
        description="Primary tense for narration",
    )
    tone: str = Field(
        default="dramatic",
        description="Overall tone (e.g., dramatic, dark, humorous, satirical)",
    )
    voice: str = Field(
        default="neutral",
        description="Narrative voice (e.g., formal, casual, poetic)",
    )

    # Constraints
    disallowed_words: List[str] = Field(
        default_factory=lambda: ["suddenly", "very", "really"],
        description="Words to avoid in generated text",
    )
    max_pov_switches_per_scene: int = Field(
        default=0,
        description="Maximum allowed POV switches within a scene",
    )
    enforce_tense_consistency: bool = Field(
        default=True,
        description="Enforce consistent tense throughout",
    )
    max_adjectives_per_sentence: int = Field(
        default=3,
        description="Maximum adjectives allowed per sentence",
    )

    # Quality parameters
    min_scene_length: int = Field(
        default=800,
        description="Minimum word count per scene",
    )
    max_scene_length: int = Field(
        default=3000,
        description="Maximum word count per scene",
    )
    target_length: int = Field(
        default=80000,
        description="Target total novel word count",
    )

    # Genre-specific settings
    genre: Optional[str] = Field(
        None,
        description="Genre (e.g., fantasy, sci-fi, thriller)",
    )
    subgenre: Optional[str] = Field(
        None,
        description="Subgenre for more specific styling",
    )


class RubricConfig(BaseModel):
    """
    Quality grading rubric configuration.

    Defines the weighted criteria for evaluating scene quality.
    """

    # Weighted criteria (should sum to 100)
    weights: Dict[str, float] = Field(
        default_factory=lambda: {
            "clarity": 15.0,
            "stakes": 15.0,
            "pacing": 15.0,
            "continuity": 20.0,
            "voice": 10.0,
            "dialogue": 10.0,
            "description": 10.0,
            "grammar": 5.0,
        },
        description="Weighted scoring criteria (should sum to 100)",
    )

    pass_threshold: float = Field(
        default=78.0,
        ge=0.0,
        le=100.0,
        description="Minimum score to pass (0-100)",
    )

    max_revision_loops: int = Field(
        default=3,
        ge=0,
        description="Maximum revision attempts per scene",
    )


class NovelForgeOptions(BaseModel):
    """
    Complete configuration for NovelForge client.

    Combines all configuration options for novel generation.
    """

    job_id: Optional[str] = Field(
        None,
        description="Unique identifier for this generation job",
    )

    artifacts_dir: str = Field(
        default="./artifacts",
        description="Directory for storing artifacts",
    )

    style: StyleConfig = Field(
        default_factory=StyleConfig,
        description="Style configuration",
    )

    rubric: RubricConfig = Field(
        default_factory=RubricConfig,
        description="Grading rubric configuration",
    )

    # API configuration
    api_key: Optional[str] = Field(
        None,
        description="Anthropic API key (if not in environment)",
    )

    model: str = Field(
        default="claude-sonnet-4-5-20250929",
        description="Claude model to use for agents",
    )

    # Storage configuration
    storage_backend: Literal["filesystem", "memory"] = Field(
        default="filesystem",
        description="Storage backend type",
    )

    # Workflow configuration
    auto_continue: bool = Field(
        default=True,
        description="Automatically continue to next stage after completion",
    )

    save_intermediate: bool = Field(
        default=True,
        description="Save intermediate artifacts during generation",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "novel_001",
                "artifacts_dir": "./artifacts",
                "style": {
                    "pov": "third_person_limited",
                    "tense": "past",
                    "tone": "dramatic",
                    "genre": "fantasy",
                },
                "rubric": {
                    "pass_threshold": 78.0,
                    "max_revision_loops": 3,
                },
            }
        }
