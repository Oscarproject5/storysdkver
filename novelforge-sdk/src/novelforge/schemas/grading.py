"""
Grading schema for scene quality assessment.
"""

from typing import List
from pydantic import BaseModel, Field


class RubricScore(BaseModel):
    """Individual rubric criterion score."""

    criterion: str = Field(..., description="Name of the criterion being scored")

    score: float = Field(..., description="Raw score for this criterion (0-10)", ge=0.0, le=10.0)

    weight: float = Field(..., description="Weight for this criterion", ge=0.0, le=100.0)

    weighted_score: float = Field(
        ...,
        description="Score after applying weight",
        ge=0.0,
        le=100.0,
    )

    feedback: str = Field(..., description="Specific feedback for this criterion")


class GradeReport(BaseModel):
    """
    Output from GraderAgent.

    Contains the complete quality assessment of a scene.
    """

    total_score: float = Field(..., description="Final weighted score (0-100)", ge=0.0, le=100.0)

    passed: bool = Field(..., description="True if score meets threshold")

    scores: List[RubricScore] = Field(
        default_factory=list,
        description="Individual criterion scores",
        min_length=1,
    )

    overall_feedback: str = Field(..., description="Summary feedback", min_length=50)

    class Config:
        json_schema_extra = {
            "example": {
                "total_score": 82.5,
                "passed": True,
                "scores": [
                    {
                        "criterion": "clarity",
                        "score": 8.5,
                        "weight": 15.0,
                        "weighted_score": 12.75,
                        "feedback": "Prose is clear and easy to follow. Good sentence structure.",
                    },
                    {
                        "criterion": "stakes",
                        "score": 9.0,
                        "weight": 15.0,
                        "weighted_score": 13.5,
                        "feedback": "Stakes are well-established. Reader understands what's at risk.",
                    },
                    {
                        "criterion": "pacing",
                        "score": 7.5,
                        "weight": 15.0,
                        "weighted_score": 11.25,
                        "feedback": "Good pacing overall. Could tighten the middle section slightly.",
                    },
                ],
                "overall_feedback": "Strong scene with clear goals and good characterization. Minor pacing issues in the middle. Overall quality is high and meets standards for publication.",
            }
        }
