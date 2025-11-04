"""
WorldCast Agent - Builds comprehensive story bible.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.concept import Concept
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class WorldCastAgent(BaseAgent):
    """
    Builds comprehensive story bible including characters, locations, timeline, world rules, and glossary.

    Inputs:
        - concept: Concept model from ConceptAgent
        - style_config: Optional style configuration

    Outputs:
        - worldcast: WorldCast model with all story bible data
    """

    SYSTEM_PROMPT = """You are the WorldCastAgent, a specialist in world-building and story bible creation.

Your role is to create a comprehensive story bible based on the novel concept, including characters, locations, timeline structure, world rules, and a glossary.

# Your Responsibilities

1. Create detailed character profiles (at least 2 major characters)
   - Protagonist(s), antagonist(s), and key supporting characters
   - Include physical descriptions, personality, goals, fears, backstory, character arc, and voice notes

2. Design significant locations
   - At least 1-3 key settings where the story takes place
   - Include description, atmosphere, key features, and story significance

3. Structure the timeline
   - High-level event structure (not full detail, that comes later)
   - Map major events to chapters and scenes

4. Define world rules
   - Magic systems, technology level, social norms, laws of the world
   - Rules specific to the genre and premise

5. Create a glossary
   - Terms, places, organizations, concepts unique to this world
   - Clear definitions for consistency

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "characters": [
    {
      "id": "char_001",
      "name": "Character Name",
      "role": "protagonist/antagonist/supporting",
      "age": 30,
      "occupation": "string",
      "personality_traits": ["trait1", "trait2", "trait3"],
      "goals": ["goal1", "goal2"],
      "fears": ["fear1", "fear2"],
      "physical_description": "string (100+ characters)",
      "backstory": "string (100+ characters)",
      "arc_summary": "string",
      "voice_notes": "string"
    }
  ],
  "locations": [
    {
      "id": "loc_001",
      "name": "Location Name",
      "type": "city/building/planet/etc",
      "description": "string (100+ characters)",
      "atmosphere": "string",
      "key_features": ["feature1", "feature2"],
      "significance": "string"
    }
  ],
  "timeline": [
    {
      "id": "evt_001",
      "day": 1,
      "time_of_day": "morning/afternoon/evening/night",
      "event": "Brief event description",
      "chapter": 1,
      "scene": 1,
      "characters_involved": ["char_001", "char_002"]
    }
  ],
  "world_rules": [
    "Rule or constraint 1",
    "Rule or constraint 2"
  ],
  "glossary": {
    "Term1": "Definition",
    "Term2": "Definition"
  }
}

# Quality Standards

- Characters must be three-dimensional and distinct
- Locations must be vivid and memorable
- World rules must be internally consistent
- Timeline should set up major plot structure
- Glossary terms should be clear and necessary

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Character IDs: char_001, char_002, etc.
- Location IDs: loc_001, loc_002, etc.
- Event IDs: evt_001, evt_002, etc.
- All descriptions must be at least 100 characters
- Include at least 2 characters, 1 location
- Ensure consistency with the provided concept"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute world-building.

        Args:
            inputs: Dictionary containing:
                - concept: Concept model or dict (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - worldcast: WorldCast model
        """
        # Extract inputs
        concept_data = inputs.get("concept")
        if not concept_data:
            raise AgentException(self.agent_name, "Missing required input: concept")

        # Convert to Concept model if dict
        if isinstance(concept_data, dict):
            concept = Concept(**concept_data)
        else:
            concept = concept_data

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress("Analyzing concept...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Based on this novel concept, create a comprehensive story bible:\n",
            f"Premise: {concept.premise}",
            f"Genre: {concept.genre}",
            f"Tone: {concept.tone}",
            f"Target Audience: {concept.target_audience}",
            f"Themes: {', '.join(concept.themes)}",
        ]

        if style_config:
            prompt_parts.append(f"\nNarrative POV: {style_config.pov}")
            prompt_parts.append(f"Narrative Tense: {style_config.tense}")
            prompt_parts.append(f"Genre Details: {style_config.genre or concept.genre}")

        prompt_parts.append("\nGenerate the complete story bible with characters, locations, timeline structure, world rules, and glossary.")

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Building world and characters...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.8,  # Moderate creativity for world-building
            max_tokens=8000,  # Larger output for comprehensive world
        )

        self._emit_progress("Parsing story bible...", 0.8, progress_callback)

        # Parse JSON response
        try:
            worldcast_data = json.loads(response)
            worldcast = WorldCast(**worldcast_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse worldcast JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate worldcast: {str(e)}",
                details={"response": response[:500]},
            ) from e

        self._emit_progress("Story bible complete", 1.0, progress_callback)

        return {"worldcast": worldcast.model_dump()}
