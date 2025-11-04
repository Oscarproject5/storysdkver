"""
Concept Agent - Generates initial story concept.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.concept import Concept
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class ConceptAgent(BaseAgent):
    """
    Generates initial story concept including premise, genre, tone, themes, and tagline.

    Inputs:
        - user_prompt: User's story idea or direction
        - style_config: Optional style configuration

    Outputs:
        - concept: Concept model with all fields populated
    """

    SYSTEM_PROMPT = """You are the ConceptAgent, a specialist in story concept development.

Your role is to generate compelling novel concepts based on user prompts or create original concepts.

# Your Responsibilities

1. Generate a clear, engaging premise (2-3 sentences)
2. Identify the appropriate genre and tone
3. Define the target audience
4. Extract or create 2-5 major themes
5. Craft a compelling one-line tagline

# Output Format

You must return ONLY a valid JSON object with these exact fields:
{
  "premise": "string (2-3 sentences, 50+ characters)",
  "genre": "string (e.g., Fantasy, Sci-Fi, Thriller)",
  "tone": "string (e.g., dark, hopeful, comedic)",
  "target_audience": "string (e.g., Young Adult, Adult)",
  "themes": ["theme1", "theme2", "theme3"],
  "tagline": "string (compelling one-liner, max 200 characters)"
}

# Quality Standards

- Premise must be specific and intriguing
- Themes should be meaningful and interconnected
- Tagline must hook the reader immediately
- Ensure all elements are cohesive

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Do not include any text before or after the JSON
- Ensure all required fields are present
- Premise must be at least 50 characters
- Include 2-5 themes"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute concept generation.

        Args:
            inputs: Dictionary containing:
                - user_prompt: User's story idea (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - concept: Concept model
        """
        # Extract inputs
        user_prompt = inputs.get("user_prompt", "")
        style_config: Optional[StyleConfig] = inputs.get("style_config")

        if not user_prompt:
            user_prompt = "Generate an original, compelling novel concept"

        self._emit_progress("Analyzing user prompt...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [f"User's story idea: {user_prompt}"]

        if style_config:
            prompt_parts.append(f"\nDesired genre: {style_config.genre or 'any'}")
            prompt_parts.append(f"Desired tone: {style_config.tone}")

        prompt_parts.append("\nGenerate a complete novel concept based on this idea.")

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Generating concept...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.9,  # High creativity for concept generation
            max_tokens=2048,
        )

        self._emit_progress("Parsing concept...", 0.8, progress_callback)

        # Parse JSON response
        try:
            concept_data = json.loads(response)
            concept = Concept(**concept_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse concept JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate concept: {str(e)}",
                details={"response": response[:500]},
            ) from e

        self._emit_progress("Concept generation complete", 1.0, progress_callback)

        return {"concept": concept.model_dump()}
