"""
Continuity Agent - Checks for consistency and contradictions.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.scene import SceneCard
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.validation import ValidationReport
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class ContinuityAgent(BaseAgent):
    """
    Checks scene for continuity errors and contradictions.

    Inputs:
        - scene_content: Drafted scene prose
        - scene_card: SceneCard for expected structure
        - worldcast: WorldCast for reference data

    Outputs:
        - validation_report: ValidationReport with issues found
    """

    SYSTEM_PROMPT = """You are the ContinuityAgent, a specialist in story consistency and continuity checking.

Your role is to identify contradictions, inconsistencies, and errors in drafted scenes.

# Your Responsibilities

1. Check timeline consistency:
   - Events occur in logical order
   - Time references make sense
   - Character locations are plausible

2. Verify character consistency:
   - Characters behave according to their profiles
   - Personality remains consistent
   - Knowledge/abilities don't appear/disappear

3. Check POV consistency:
   - Scene stays in designated POV
   - No head-hopping or omniscient slips
   - POV character's knowledge is appropriate

4. Verify tense consistency:
   - Tense remains consistent throughout
   - Flashbacks are clearly marked

5. Check prop/location consistency:
   - Objects mentioned in scene card appear
   - Locations match descriptions
   - Physical details don't contradict

6. Validate glossary terms:
   - Terms are used correctly
   - Definitions match established meanings

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "ok": true/false,
  "issues": [
    {
      "type": "TIMELINE|POV|TENSE|GLOSSARY|PROP|VOICE|CHARACTER|LOCATION|STYLE",
      "severity": "critical|major|minor",
      "location": "Line reference or general scene area",
      "evidence": "The problematic text or description",
      "fix_suggestion": "How to fix this issue"
    }
  ],
  "summary": "Human-readable summary of findings"
}

# Issue Type Definitions

- **TIMELINE**: Events out of order, impossible timing
- **POV**: POV breaks, head-hopping, wrong perspective
- **TENSE**: Tense shifts without reason
- **GLOSSARY**: Incorrect use of world-specific terms
- **PROP**: Missing or contradictory props/objects
- **VOICE**: Character voice inconsistent with profile
- **CHARACTER**: Character behavior contradicts profile
- **LOCATION**: Setting details contradict worldcast
- **STYLE**: Breaks style rules (disallowed words, etc.)

# Severity Levels

- **critical**: Must be fixed, breaks story logic
- **major**: Should be fixed, noticeable problem
- **minor**: Could be improved, small issue

# Quality Standards

- Be thorough but fair
- Provide specific evidence
- Offer constructive fix suggestions
- If no issues found, return ok: true with empty issues array

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Every issue must have all required fields
- Evidence should quote actual text when possible
- Fix suggestions should be specific and actionable"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute continuity checking.

        Args:
            inputs: Dictionary containing:
                - scene_content: Scene prose (required)
                - scene_card: SceneCard model or dict (required)
                - worldcast: WorldCast model or dict (required)

        Returns:
            Dictionary containing:
                - validation_report: ValidationReport model
        """
        # Extract inputs
        scene_content = inputs.get("scene_content")
        scene_data = inputs.get("scene_card")
        worldcast_data = inputs.get("worldcast")

        if not scene_content:
            raise AgentException(self.agent_name, "Missing required input: scene_content")
        if not scene_data:
            raise AgentException(self.agent_name, "Missing required input: scene_card")
        if not worldcast_data:
            raise AgentException(self.agent_name, "Missing required input: worldcast")

        # Convert to models if dicts
        if isinstance(scene_data, dict):
            scene = SceneCard(**scene_data)
        else:
            scene = scene_data

        if isinstance(worldcast_data, dict):
            worldcast = WorldCast(**worldcast_data)
        else:
            worldcast = worldcast_data

        self._emit_progress("Analyzing scene for continuity...", 0.1, progress_callback)

        # Find POV character
        pov_character = next(
            (c for c in worldcast.characters if c.id == scene.pov_character_id),
            None
        )

        # Find location
        location = next(
            (l for l in worldcast.locations if l.id == scene.location_id),
            None
        )

        # Build user prompt
        prompt_parts = [
            "Check this scene for continuity errors and inconsistencies:\n",
            "## Scene Prose",
            "```",
            scene_content,
            "```",
            "",
            "## Expected Structure",
            f"Scene ID: {scene.scene_id}",
            f"POV Character: {pov_character.name if pov_character else scene.pov_character_id}",
            f"Location: {location.name if location else scene.location_id}",
            f"Goal: {scene.goal}",
            f"Conflict: {scene.conflict}",
            f"Outcome: {scene.outcome}",
            "",
            "## Scene Beats (should appear in order)",
        ]

        for i, beat in enumerate(scene.beats, 1):
            prompt_parts.append(f"{i}. {beat}")

        if pov_character:
            prompt_parts.append("\n## POV Character Profile")
            prompt_parts.append(f"Name: {pov_character.name}")
            prompt_parts.append(f"Personality: {', '.join(pov_character.personality_traits)}")
            prompt_parts.append(f"Voice: {pov_character.voice_notes}")

        if location:
            prompt_parts.append("\n## Location Details")
            prompt_parts.append(f"Description: {location.description}")
            prompt_parts.append(f"Atmosphere: {location.atmosphere}")

        if worldcast.glossary:
            prompt_parts.append("\n## Glossary Terms")
            for term, definition in list(worldcast.glossary.items())[:10]:
                prompt_parts.append(f"- {term}: {definition}")

        prompt_parts.append(
            "\nIdentify any continuity errors, contradictions, or inconsistencies. "
            "Return a validation report with all issues found."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Checking for issues...", 0.5, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.3,  # Low temperature for analytical task
            max_tokens=3000,
        )

        self._emit_progress("Parsing validation results...", 0.9, progress_callback)

        # Parse JSON response
        try:
            report_data = json.loads(response)
            report = ValidationReport(**report_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse validation report JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate report: {str(e)}",
                details={"response": response[:500]},
            ) from e

        issue_count = len(report.issues)
        self._emit_progress(
            f"Continuity check complete ({issue_count} issues found)",
            1.0,
            progress_callback
        )

        return {"validation_report": report.model_dump()}
