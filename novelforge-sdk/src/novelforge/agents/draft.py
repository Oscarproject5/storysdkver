"""
Draft Agent - Writes raw prose from scene cards.
"""

from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.scene import SceneCard
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class DraftAgent(BaseAgent):
    """
    Writes raw prose from scene cards.

    Inputs:
        - scene_card: SceneCard model from ScenePlannerAgent
        - worldcast: WorldCast model for character/location reference
        - style_config: Optional style configuration

    Outputs:
        - content: Raw prose in markdown format
        - word_count: Number of words in the scene
    """

    SYSTEM_PROMPT = """You are the DraftAgent, a specialist in creative prose writing.

Your role is to write vivid, engaging scenes based on detailed scene cards.

# Your Responsibilities

1. Write the scene prose following the provided structure:
   - POV character perspective
   - Goal/conflict/outcome progression
   - Scene beats in order
   - Appropriate mood and atmosphere

2. Show, don't tell:
   - Use concrete sensory details
   - Reveal character through action and dialogue
   - Build tension naturally

3. Follow style constraints:
   - POV (first-person, third-person limited, etc.)
   - Tense (past, present)
   - Tone (dramatic, dark, humorous, etc.)
   - Word count target

4. Incorporate world elements:
   - Character personalities and voices
   - Location atmosphere and details
   - Props and objects meaningfully

# Output Format

Return ONLY the scene prose in markdown format. No JSON, no metadata - just the story text.

The prose should:
- Start immediately with the scene action
- Flow naturally through all scene beats
- End at a natural transition point
- Be within target word count (800-3000 words typical)

# Writing Quality Standards

**Show vs Tell:**
- ✓ "Her hands trembled as she reached for the door"
- ✗ "She was nervous"

**Sensory Details:**
- Include at least 2-3 senses per scene
- Use specific, vivid descriptions
- Avoid clichés and purple prose

**Dialogue:**
- Each character has distinct voice
- Dialogue serves purpose (reveals character, advances plot, builds tension)
- Use action beats between dialogue

**Pacing:**
- Match scene's emotional intensity
- Vary sentence length for rhythm
- Build to scene climax/outcome

**POV Consistency:**
- Stay in designated POV character's head
- No head-hopping or omniscient insights
- Filter everything through POV character's experience

# Critical Rules

- Return ONLY prose, no markdown code blocks around it
- Stay in the specified POV and tense
- Hit the scene beats in order
- Respect word count targets
- Make every sentence earn its place
- End the scene at a natural stopping point"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute scene drafting.

        Args:
            inputs: Dictionary containing:
                - scene_card: SceneCard model or dict (required)
                - worldcast: WorldCast model or dict (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - content: Scene prose (markdown string)
                - word_count: Number of words
        """
        # Extract inputs
        scene_data = inputs.get("scene_card")
        worldcast_data = inputs.get("worldcast")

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

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress(f"Preparing to draft {scene.scene_id}...", 0.1, progress_callback)

        # Find POV character
        pov_character = next(
            (c for c in worldcast.characters if c.id == scene.pov_character_id),
            None
        )

        if not pov_character:
            raise AgentException(
                self.agent_name,
                f"POV character {scene.pov_character_id} not found in worldcast"
            )

        # Find location
        location = next(
            (l for l in worldcast.locations if l.id == scene.location_id),
            None
        )

        if not location:
            raise AgentException(
                self.agent_name,
                f"Location {scene.location_id} not found in worldcast"
            )

        # Find other characters present
        characters_present = [
            c for c in worldcast.characters
            if c.id in scene.characters_present
        ]

        # Build user prompt
        prompt_parts = [
            "Write the prose for this scene:\n",
            "## Scene Structure",
            f"Scene ID: {scene.scene_id}",
            f"Chapter: {scene.chapter}, Scene: {scene.scene_number}",
            f"Day: {scene.day}, Time: {scene.time_of_day}",
            f"Mood: {scene.mood}",
            "",
            "## Goal/Conflict/Outcome",
            f"Goal: {scene.goal}",
            f"Conflict: {scene.conflict}",
            f"Outcome: {scene.outcome}",
            "",
            "## Scene Beats (follow in order)",
        ]

        for i, beat in enumerate(scene.beats, 1):
            prompt_parts.append(f"{i}. {beat}")

        prompt_parts.append("\n## POV Character")
        prompt_parts.append(f"Name: {pov_character.name}")
        prompt_parts.append(f"Role: {pov_character.role}")
        prompt_parts.append(f"Personality: {', '.join(pov_character.personality_traits[:5])}")
        prompt_parts.append(f"Voice Notes: {pov_character.voice_notes}")

        prompt_parts.append("\n## Location")
        prompt_parts.append(f"Name: {location.name}")
        prompt_parts.append(f"Description: {location.description}")
        prompt_parts.append(f"Atmosphere: {location.atmosphere}")

        if characters_present:
            prompt_parts.append("\n## Other Characters Present")
            for char in characters_present:
                if char.id != scene.pov_character_id:
                    prompt_parts.append(f"- {char.name}: {char.voice_notes}")

        if scene.key_props:
            prompt_parts.append(f"\n## Key Props: {', '.join(scene.key_props)}")

        if style_config:
            prompt_parts.append("\n## Style Requirements")
            prompt_parts.append(f"POV: {style_config.pov}")
            prompt_parts.append(f"Tense: {style_config.tense}")
            prompt_parts.append(f"Tone: {style_config.tone}")
            prompt_parts.append(f"Target length: {style_config.min_scene_length}-{style_config.max_scene_length} words")
            if style_config.disallowed_words:
                prompt_parts.append(f"Avoid these words: {', '.join(style_config.disallowed_words[:10])}")

        prompt_parts.append(
            "\nWrite the complete scene prose now. Show, don't tell. Make it vivid and engaging."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress(f"Writing {scene.scene_id}...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.9,  # High creativity for prose
            max_tokens=4096,
        )

        self._emit_progress("Finalizing draft...", 0.9, progress_callback)

        # Count words
        word_count = len(response.split())

        self._emit_progress(
            f"Draft complete ({word_count} words)",
            1.0,
            progress_callback
        )

        return {
            "content": response,
            "word_count": word_count,
            "scene_id": scene.scene_id,
        }
