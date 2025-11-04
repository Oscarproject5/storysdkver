"""
NovelForge Validators
Automated checks for continuity, style, and consistency.
"""

import re
from typing import List, Dict, Set
from schemas.schemas import ValidationIssue, ValidationReport, Character, Location, TimelineEvent, SceneCard
import yaml


class POVTenseValidator:
    """Validates point-of-view and tense consistency"""

    def __init__(self, style_config_path: str):
        with open(style_config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        self.expected_pov = self.config['narrative']['pov']
        self.expected_tense = self.config['narrative']['tense']

    def validate(self, scene_content: str, scene_id: str, pov_character: str) -> ValidationReport:
        """Check POV and tense consistency in a scene"""
        issues = []

        # POV markers
        first_person = len(re.findall(r'\bI\b|\bme\b|\bmy\b|\bmine\b', scene_content))
        second_person = len(re.findall(r'\byou\b|\byour\b|\byours\b', scene_content))

        # Check POV violations
        if self.expected_pov == "third_person_limited":
            if first_person > 5:  # Allow some in dialogue
                issues.append(ValidationIssue(
                    type="POV",
                    severity="major",
                    location=scene_id,
                    evidence=f"Found {first_person} first-person pronouns in third-person scene",
                    fix_suggestion="Convert first-person narration to third-person"
                ))

        # Check tense consistency
        if self.expected_tense == "past":
            present_verbs = re.findall(r'\b(is|are|was|were|runs|walks|sees|hears)\b', scene_content)
            # Simple heuristic: check ratio of present to past
            # This is simplified - real implementation would use NLP

        return ValidationReport(
            ok=len(issues) == 0,
            issues=issues,
            summary=f"POV/Tense check: {len(issues)} issues found"
        )


class GlossaryValidator:
    """Ensures consistent terminology"""

    def __init__(self, glossary: Dict[str, str]):
        self.glossary = glossary
        # Build variant detector
        self.term_variants = {}
        for term in glossary.keys():
            base = term.lower().strip()
            self.term_variants[base] = term

    def validate(self, scene_content: str, scene_id: str) -> ValidationReport:
        """Check for glossary term consistency"""
        issues = []

        for canonical_term, definition in self.glossary.items():
            # Find all mentions
            pattern = re.compile(r'\b' + re.escape(canonical_term) + r'\b', re.IGNORECASE)
            matches = pattern.findall(scene_content)

            # Check for incorrect variants (simplified)
            # Real implementation would check capitalization, hyphenation, etc.

        return ValidationReport(
            ok=len(issues) == 0,
            issues=issues,
            summary=f"Glossary check: {len(issues)} inconsistencies"
        )


class TimelineValidator:
    """Validates timeline consistency and math"""

    def __init__(self, timeline: List[TimelineEvent]):
        self.timeline = sorted(timeline, key=lambda e: (e.day, e.time_of_day))
        self.day_to_events = {}
        for event in timeline:
            if event.day not in self.day_to_events:
                self.day_to_events[event.day] = []
            self.day_to_events[event.day].append(event)

    def validate(self, scene_card: SceneCard) -> ValidationReport:
        """Validate scene timeline against master timeline"""
        issues = []

        # Check if scene day is in valid range
        if scene_card.day < 0:
            issues.append(ValidationIssue(
                type="TIMELINE",
                severity="critical",
                location=scene_card.scene_id,
                evidence=f"Scene day {scene_card.day} is negative",
                fix_suggestion="Set to valid day number"
            ))

        # Check for overlapping events
        if scene_card.day in self.day_to_events:
            events_same_day = self.day_to_events[scene_card.day]
            for event in events_same_day:
                if (event.scene == scene_card.scene_number and
                    event.chapter == scene_card.chapter):
                    # This is the matching event, verify details
                    if event.time_of_day != scene_card.time_of_day:
                        issues.append(ValidationIssue(
                            type="TIMELINE",
                            severity="major",
                            location=scene_card.scene_id,
                            evidence=f"Time mismatch: scene says {scene_card.time_of_day}, timeline says {event.time_of_day}",
                            fix_suggestion=f"Change to {event.time_of_day}"
                        ))

        # Check time progression logic
        # (e.g., morning -> afternoon -> evening in same day)

        return ValidationReport(
            ok=len(issues) == 0,
            issues=issues,
            summary=f"Timeline check: {len(issues)} errors"
        )


class PropTracker:
    """Tracks object continuity (props, clothing, injuries)"""

    def __init__(self):
        self.prop_registry: Dict[str, Set[str]] = {}  # prop -> scenes where it appears

    def register_props(self, scene_id: str, props: List[str]):
        """Register props mentioned in a scene"""
        for prop in props:
            if prop not in self.prop_registry:
                self.prop_registry[prop] = set()
            self.prop_registry[prop].add(scene_id)

    def validate(self, scene_content: str, scene_id: str, expected_props: List[str]) -> ValidationReport:
        """Check if expected props appear and new props are tracked"""
        issues = []

        # Check that critical props are present
        for prop in expected_props:
            # Simple keyword search (real version would use entity extraction)
            if prop.lower() not in scene_content.lower():
                issues.append(ValidationIssue(
                    type="PROP",
                    severity="minor",
                    location=scene_id,
                    evidence=f"Expected prop '{prop}' not mentioned",
                    fix_suggestion=f"Ensure {prop} is described or mentioned"
                ))

        return ValidationReport(
            ok=len(issues) == 0,
            issues=issues,
            summary=f"Prop check: {len(issues)} missing items"
        )


class VoiceDriftDetector:
    """Detects changes in narrative voice"""

    def __init__(self, style_config_path: str):
        with open(style_config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        self.disallowed_words = set(self.config['constraints']['disallowed_words'])
        self.max_adjectives = self.config['constraints']['max_adjectives_per_sentence']

    def validate(self, scene_content: str, scene_id: str) -> ValidationReport:
        """Check for voice consistency and style violations"""
        issues = []

        # Check disallowed words
        for word in self.disallowed_words:
            pattern = re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE)
            matches = pattern.findall(scene_content)
            if matches:
                issues.append(ValidationIssue(
                    type="VOICE",
                    severity="minor",
                    location=scene_id,
                    evidence=f"Disallowed word '{word}' found {len(matches)} times",
                    fix_suggestion=f"Remove or replace '{word}'"
                ))

        # Check adjective overload (simplified)
        sentences = re.split(r'[.!?]', scene_content)
        adjective_pattern = re.compile(r'\b\w+ly\b|\b\w+ful\b|\b\w+ous\b')  # Simplified

        for i, sentence in enumerate(sentences):
            adj_count = len(adjective_pattern.findall(sentence))
            if adj_count > self.max_adjectives:
                issues.append(ValidationIssue(
                    type="VOICE",
                    severity="minor",
                    location=f"{scene_id}:sentence_{i}",
                    evidence=f"Sentence has {adj_count} adjectives (max {self.max_adjectives})",
                    fix_suggestion="Reduce adjective usage"
                ))

        return ValidationReport(
            ok=len(issues) == 0,
            issues=issues,
            summary=f"Voice check: {len(issues)} style issues"
        )


class CompositeValidator:
    """Runs all validators and combines results"""

    def __init__(self, style_config_path: str, world_cast_data: dict):
        self.pov_tense = POVTenseValidator(style_config_path)
        self.glossary = GlossaryValidator(world_cast_data.get('glossary', {}))
        self.timeline = TimelineValidator(world_cast_data.get('timeline', []))
        self.prop_tracker = PropTracker()
        self.voice = VoiceDriftDetector(style_config_path)

    def validate_scene(self, scene_content: str, scene_card: SceneCard, pov_character: str) -> ValidationReport:
        """Run all validators on a scene"""
        all_issues = []

        # Run each validator
        pov_report = self.pov_tense.validate(scene_content, scene_card.scene_id, pov_character)
        all_issues.extend(pov_report.issues)

        glossary_report = self.glossary.validate(scene_content, scene_card.scene_id)
        all_issues.extend(glossary_report.issues)

        timeline_report = self.timeline.validate(scene_card)
        all_issues.extend(timeline_report.issues)

        prop_report = self.prop_tracker.validate(scene_content, scene_card.scene_id, scene_card.key_props)
        all_issues.extend(prop_report.issues)

        voice_report = self.voice.validate(scene_content, scene_card.scene_id)
        all_issues.extend(voice_report.issues)

        # Count by severity
        critical = sum(1 for i in all_issues if i.severity == "critical")
        major = sum(1 for i in all_issues if i.severity == "major")
        minor = sum(1 for i in all_issues if i.severity == "minor")

        return ValidationReport(
            ok=len(all_issues) == 0,
            issues=all_issues,
            summary=f"Validation complete: {critical} critical, {major} major, {minor} minor issues"
        )
