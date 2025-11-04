"""
Scene Planner Agent - Converts plot beats into detailed scene cards.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.plot import PlotOutline
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.scene import ScenePlan
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class ScenePlannerAgent(BaseAgent):
    """
    Converts plot beats into detailed scene cards with goal/conflict/outcome structure.

    Inputs:
        - plot: PlotOutline model from PlotArchitectAgent
        - worldcast: WorldCast model from WorldCastAgent
        - style_config: Optional style configuration

    Outputs:
        - scenes: ScenePlan model with all scene cards
    """

    SYSTEM_PROMPT = """You are the ScenePlannerAgent, a specialist in scene design and micro-structure.

Your role is to convert plot beats into detailed, actionable scene cards that writers can execute.

# Your Responsibilities

1. Break plot beats into individual scenes (2-4 scenes per beat typically)
2. For each scene, define:
   - POV character
   - Location
   - Time/day
   - Goal (what POV character wants)
   - Conflict (what stands in their way)
   - Outcome (what happens)
   - Mood and atmosphere
   - Characters present
   - Key props/objects
   - Scene beats (micro-progression within scene)

3. Ensure scenes follow goal/conflict/outcome structure
4. Maintain timeline consistency
5. Distribute POV appropriately
6. Build tension scene-by-scene

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "scenes": [
    {
      "scene_id": "scene_001_001",
      "chapter": 1,
      "scene_number": 1,
      "pov_character_id": "char_001",
      "location_id": "loc_001",
      "time_of_day": "morning/afternoon/evening/night",
      "day": 1,
      "goal": "What POV character wants (30+ chars)",
      "conflict": "What stands in their way (30+ chars)",
      "outcome": "What happens (30+ chars)",
      "mood": "Emotional atmosphere",
      "characters_present": ["char_001", "char_002"],
      "key_props": ["prop1", "prop2"],
      "beats": [
        "First micro-beat",
        "Second micro-beat",
        "Third micro-beat"
      ]
    }
  ],
  "total_scenes": 47,
  "estimated_total_words": 80000
}

# Scene ID Format

- Format: scene_{chapter:03d}_{scene:03d}
- Examples: scene_001_001, scene_001_002, scene_015_003

# Scene Structure Guidelines

**Goal/Conflict/Outcome (GCO) Method:**
- Goal: What the POV character actively wants in this scene
- Conflict: The obstacle, opposition, or complication
- Outcome: The result (success, failure, mixed, twist)

**Micro-Beats:**
- 3-8 beats per scene showing step-by-step progression
- Each beat is a single action, decision, or revelation
- Beats should escalate tension or move the scene forward

**Scene Length:**
- Target 800-3000 words per scene
- Longer for crucial scenes, shorter for transitions
- Average ~1500-2000 words

# Quality Standards

- Every scene must have clear goal/conflict/outcome
- POV must match a character from worldcast
- Locations must match worldcast
- Timeline must be internally consistent
- Characters should have logical reasons to be present
- Scenes should build on each other

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Use character IDs from worldcast (char_001, char_002, etc.)
- Use location IDs from worldcast (loc_001, loc_002, etc.)
- Goal, conflict, outcome must each be at least 30 characters
- Include 3-8 beats per scene
- Maintain chronological day progression"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute scene planning.

        Args:
            inputs: Dictionary containing:
                - plot: PlotOutline model or dict (required)
                - worldcast: WorldCast model or dict (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - scenes: ScenePlan model
        """
        # Extract inputs
        plot_data = inputs.get("plot")
        worldcast_data = inputs.get("worldcast")

        if not plot_data:
            raise AgentException(self.agent_name, "Missing required input: plot")
        if not worldcast_data:
            raise AgentException(self.agent_name, "Missing required input: worldcast")

        # Convert to models if dicts
        if isinstance(plot_data, dict):
            plot = PlotOutline(**plot_data)
        else:
            plot = plot_data

        if isinstance(worldcast_data, dict):
            worldcast = WorldCast(**worldcast_data)
        else:
            worldcast = worldcast_data

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress("Analyzing plot structure...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Convert this plot outline into detailed scene cards:\n",
            "## Plot Outline",
            f"Total Chapters: {plot.total_chapters}",
            f"Acts: {plot.acts}",
            "",
            "### Plot Beats",
        ]

        for beat in plot.beats:
            prompt_parts.append(
                f"Beat {beat.beat_number} (Act {beat.act}, Ch {beat.chapter}): {beat.description}"
            )

        prompt_parts.append("\n### Key Plot Points")
        prompt_parts.append(f"Opening Hook: {plot.opening_hook}")
        prompt_parts.append(f"Midpoint Twist: {plot.midpoint_twist}")
        prompt_parts.append(f"Climax: {plot.climax}")
        prompt_parts.append(f"Resolution: {plot.resolution}")

        prompt_parts.append("\n## Available Characters")
        for char in worldcast.characters:
            prompt_parts.append(f"- {char.id}: {char.name} ({char.role})")

        prompt_parts.append("\n## Available Locations")
        for loc in worldcast.locations:
            prompt_parts.append(f"- {loc.id}: {loc.name} ({loc.type})")

        if style_config:
            prompt_parts.append(f"\n## Style Configuration")
            prompt_parts.append(f"Target total length: {style_config.target_length} words")
            prompt_parts.append(f"Scene length range: {style_config.min_scene_length}-{style_config.max_scene_length} words")

        prompt_parts.append(
            "\nGenerate detailed scene cards for the entire novel. Break each plot beat into 2-4 scenes as needed. "
            "Ensure each scene has clear goal/conflict/outcome structure."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Planning scenes...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.7,
            max_tokens=16000,  # Large output for many scenes
        )

        self._emit_progress("Parsing scene plan...", 0.8, progress_callback)

        # Parse JSON response
        try:
            scenes_data = json.loads(response)
            scenes = ScenePlan(**scenes_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse scene plan JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate scene plan: {str(e)}",
                details={"response": response[:500]},
            ) from e

        self._emit_progress("Scene planning complete", 1.0, progress_callback)

        return {"scenes": scenes.model_dump()}
