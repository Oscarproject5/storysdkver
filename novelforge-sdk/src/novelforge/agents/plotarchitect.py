"""
Plot Architect Agent - Creates detailed plot outline.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.concept import Concept
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.plot import PlotOutline
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class PlotArchitectAgent(BaseAgent):
    """
    Creates detailed plot outline with acts, beats, and key plot points.

    Inputs:
        - concept: Concept model from ConceptAgent
        - worldcast: WorldCast model from WorldCastAgent
        - style_config: Optional style configuration

    Outputs:
        - plot: PlotOutline model with acts, beats, and structure
    """

    SYSTEM_PROMPT = """You are the PlotArchitectAgent, a specialist in story structure and plot development.

Your role is to create a detailed plot outline based on the concept and story bible, following proven narrative structures.

# Your Responsibilities

1. Structure the plot into acts (typically 3-act structure)
2. Break down the story into plot beats aligned with the concept
3. Define key plot points:
   - Opening hook
   - Midpoint twist/revelation
   - Climax
   - Resolution
4. Estimate chapter and word count distribution
5. Ensure beats follow logical progression and build tension

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "acts": 3,
  "total_chapters": 20,
  "beats": [
    {
      "beat_number": 1,
      "act": 1,
      "description": "Detailed description of what happens (50+ chars)",
      "chapter": 1,
      "estimated_word_count": 3000
    }
  ],
  "opening_hook": "The opening hook (50+ chars)",
  "midpoint_twist": "Major midpoint revelation (50+ chars)",
  "climax": "The climactic moment (50+ chars)",
  "resolution": "How the story resolves (50+ chars)"
}

# Story Structure Guidelines

**Act 1 (Setup - 25%):**
- Introduce protagonist and world
- Establish ordinary world
- Inciting incident
- First plot point (commitment to journey)

**Act 2 (Confrontation - 50%):**
- Rising action and complications
- Midpoint twist/revelation
- Escalating stakes
- Second plot point (darkest moment)

**Act 3 (Resolution - 25%):**
- Final confrontation/climax
- Resolution of conflicts
- Character transformation
- Denouement

# Quality Standards

- Each beat should be specific and actionable
- Beats should build logically on each other
- Include 8-15 major plot beats minimum
- Word count distribution should be realistic
- Structure should serve the concept and themes
- Ensure character arcs align with plot progression

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- All descriptions must be at least 50 characters
- estimated_word_count should be 500-5000 per beat
- Beats should flow chronologically
- Total chapters should be realistic for target length (15-30 typical)"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute plot architecture.

        Args:
            inputs: Dictionary containing:
                - concept: Concept model or dict (required)
                - worldcast: WorldCast model or dict (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - plot: PlotOutline model
        """
        # Extract inputs
        concept_data = inputs.get("concept")
        worldcast_data = inputs.get("worldcast")

        if not concept_data:
            raise AgentException(self.agent_name, "Missing required input: concept")
        if not worldcast_data:
            raise AgentException(self.agent_name, "Missing required input: worldcast")

        # Convert to models if dicts
        if isinstance(concept_data, dict):
            concept = Concept(**concept_data)
        else:
            concept = concept_data

        if isinstance(worldcast_data, dict):
            worldcast = WorldCast(**worldcast_data)
        else:
            worldcast = worldcast_data

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress("Analyzing concept and world...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Based on this novel concept and story bible, create a detailed plot outline:\n",
            "## Concept",
            f"Premise: {concept.premise}",
            f"Genre: {concept.genre}",
            f"Tone: {concept.tone}",
            f"Themes: {', '.join(concept.themes)}",
            f"Tagline: {concept.tagline}",
            "",
            "## Characters",
        ]

        # Add character summaries
        for char in worldcast.characters[:5]:  # Limit to top 5 for context
            prompt_parts.append(f"- {char.name} ({char.role}): {char.arc_summary}")

        prompt_parts.append("\n## World Rules")
        for rule in worldcast.world_rules[:5]:
            prompt_parts.append(f"- {rule}")

        if style_config:
            prompt_parts.append(f"\n## Style Configuration")
            prompt_parts.append(f"Target length: {style_config.target_length} words")
            prompt_parts.append(f"Genre: {style_config.genre or concept.genre}")

        prompt_parts.append(
            "\nGenerate a complete plot outline with acts, beats, and key plot points that brings this story to life."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Structuring plot...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.8,
            max_tokens=6000,
        )

        self._emit_progress("Parsing plot structure...", 0.8, progress_callback)

        # Parse JSON response
        try:
            plot_data = json.loads(response)
            plot = PlotOutline(**plot_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse plot JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate plot: {str(e)}",
                details={"response": response[:500]},
            ) from e

        self._emit_progress("Plot outline complete", 1.0, progress_callback)

        return {"plot": plot.model_dump()}
