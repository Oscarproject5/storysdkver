"""
NovelForge Data Schemas
Defines the structure of all JSON artifacts passed between agents.
"""

from typing import List, Dict, Optional, Literal
from dataclasses import dataclass, asdict
import json


@dataclass
class Concept:
    """Story concept from ConceptAgent"""
    premise: str
    genre: str
    tone: str
    target_audience: str
    themes: List[str]
    tagline: str


@dataclass
class Character:
    """Character definition"""
    id: str
    name: str
    role: str  # protagonist, antagonist, supporting, etc.
    age: Optional[int]
    occupation: str
    personality_traits: List[str]
    goals: List[str]
    fears: List[str]
    physical_description: str
    backstory: str
    arc_summary: str
    voice_notes: str  # How they speak


@dataclass
class Location:
    """Setting/location definition"""
    id: str
    name: str
    type: str  # city, building, wilderness, etc.
    description: str
    atmosphere: str
    key_features: List[str]
    significance: str


@dataclass
class TimelineEvent:
    """Single event in story timeline"""
    id: str
    day: int
    time_of_day: str  # morning, afternoon, evening, night
    event: str
    chapter: int
    scene: int
    characters_involved: List[str]


@dataclass
class WorldCast:
    """Complete story bible from WorldCastAgent"""
    characters: List[Character]
    locations: List[Location]
    timeline: List[TimelineEvent]
    world_rules: List[str]  # Magic system, tech level, social norms
    glossary: Dict[str, str]  # Terms and their definitions


@dataclass
class PlotBeat:
    """Single story beat"""
    beat_number: int
    act: int
    description: str
    chapter: int
    estimated_word_count: int


@dataclass
class PlotOutline:
    """Full plot structure from PlotArchitect"""
    acts: int
    total_chapters: int
    beats: List[PlotBeat]
    opening_hook: str
    midpoint_twist: str
    climax: str
    resolution: str


@dataclass
class SceneCard:
    """Detailed scene specification"""
    scene_id: str
    chapter: int
    scene_number: int
    pov_character_id: str
    location_id: str
    time_of_day: str
    day: int
    goal: str  # What POV character wants
    conflict: str  # What stands in their way
    outcome: str  # What happens
    mood: str
    characters_present: List[str]
    key_props: List[str]
    beats: List[str]  # Micro-beats within scene


@dataclass
class ScenePlan:
    """Collection of scene cards from ScenePlanner"""
    scenes: List[SceneCard]


@dataclass
class DraftScene:
    """Drafted prose from DraftAgent"""
    scene_id: str
    content: str  # Markdown prose
    word_count: int
    version: int


@dataclass
class ValidationIssue:
    """Single continuity/style issue"""
    type: str  # TIMELINE, POV, TENSE, GLOSSARY, PROP, VOICE
    severity: str  # critical, major, minor
    location: str  # scene_id or line reference
    evidence: str
    fix_suggestion: str


@dataclass
class ValidationReport:
    """Output from ContinuityAgent or validators"""
    ok: bool
    issues: List[ValidationIssue]
    summary: str


@dataclass
class RubricScore:
    """Individual rubric criterion score"""
    criterion: str
    score: float  # 0-10
    weight: float
    weighted_score: float
    feedback: str


@dataclass
class GradeReport:
    """Output from RubricGrader"""
    total_score: float  # 0-100
    passed: bool  # >= threshold
    scores: List[RubricScore]
    overall_feedback: str


@dataclass
class Manuscript:
    """Final packaged output"""
    title: str
    author: str
    word_count: int
    chapters: List[str]  # List of chapter content
    metadata: Dict[str, any]


# Helper functions
def to_json(obj) -> str:
    """Convert dataclass to JSON string"""
    return json.dumps(asdict(obj), indent=2)


def save_json(obj, filepath: str):
    """Save dataclass to JSON file"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(asdict(obj), f, indent=2)


def load_json(filepath: str) -> dict:
    """Load JSON from file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)
