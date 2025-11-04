"""
Validation schema for continuity and quality checking.
"""

from typing import List, Literal
from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):
    """Single continuity or style issue found during validation."""

    type: Literal[
        "TIMELINE",
        "POV",
        "TENSE",
        "GLOSSARY",
        "PROP",
        "VOICE",
        "CHARACTER",
        "LOCATION",
        "STYLE",
    ] = Field(..., description="Type of validation issue")

    severity: Literal["critical", "major", "minor"] = Field(
        ...,
        description="Severity level of the issue",
    )

    location: str = Field(..., description="Where the issue occurs (scene_id or line reference)")

    evidence: str = Field(..., description="The problematic text or description")

    fix_suggestion: str = Field(..., description="Suggested fix for the issue")


class ValidationReport(BaseModel):
    """
    Output from ContinuityAgent or validators.

    Contains all issues found during validation.
    """

    ok: bool = Field(..., description="True if no issues found")

    issues: List[ValidationIssue] = Field(
        default_factory=list,
        description="List of all validation issues",
    )

    summary: str = Field(..., description="Human-readable summary of validation results")

    class Config:
        json_schema_extra = {
            "example": {
                "ok": False,
                "issues": [
                    {
                        "type": "TIMELINE",
                        "severity": "major",
                        "location": "scene_003_002",
                        "evidence": "Character arrives at location before leaving previous location",
                        "fix_suggestion": "Adjust timeline or add transition scene",
                    },
                    {
                        "type": "POV",
                        "severity": "minor",
                        "location": "scene_002_001, line 45",
                        "evidence": "POV briefly shifts to secondary character's thoughts",
                        "fix_suggestion": "Rewrite from POV character's perspective only",
                    },
                ],
                "summary": "Found 2 issues: 1 major (timeline), 1 minor (POV)",
            }
        }
