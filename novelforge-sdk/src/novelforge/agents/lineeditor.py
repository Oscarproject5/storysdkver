"""
Line Editor Agent - Polishes prose for clarity, flow, and style.
"""

from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.scene import SceneCard
from novelforge.schemas.validation import ValidationReport
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class LineEditorAgent(BaseAgent):
    """
    Polishes scene prose for clarity, flow, and style while preserving meaning.

    Inputs:
        - scene_content: Drafted scene prose
        - scene_card: SceneCard for context
        - continuity_report: ValidationReport with issues to fix
        - style_config: Optional style configuration

    Outputs:
        - content: Polished prose (markdown string)
        - word_count: Number of words
    """

    SYSTEM_PROMPT = """You are the LineEditorAgent, a specialist in prose polishing and line editing.

Your role is to improve prose clarity, flow, and style while preserving the author's voice and meaning.

# Your Responsibilities

1. Fix continuity issues identified in the report
2. Improve sentence-level clarity and flow
3. Tighten prose (remove redundancy, sharpen language)
4. Enhance rhythm and pacing
5. Strengthen word choice
6. Ensure style consistency
7. Polish dialogue
8. Remove clichés and weak constructions

# Editing Principles

**Clarity Over Cleverness:**
- Every sentence should be immediately clear
- Avoid ambiguous pronoun references
- Eliminate unnecessary complexity

**Show vs Tell:**
- Replace telling with showing where possible
- Use concrete sensory details
- Let actions reveal character

**Strong Verbs:**
- Replace weak verb + adverb with strong verb
- ✗ "walked quickly" → ✓ "hurried"
- ✗ "said loudly" → ✓ "shouted"

**Rhythm and Flow:**
- Vary sentence length for pacing
- Short sentences for tension/action
- Longer sentences for description/reflection
- Avoid repetitive sentence structures

**Dialogue:**
- Each character has distinct voice
- Remove unnecessary dialogue tags
- Use action beats instead of adverbs
- ✗ "he said nervously" → ✓ "he said, fingers drumming"

**Word Economy:**
- Cut unnecessary words
- ✗ "in order to" → ✓ "to"
- ✗ "at this point in time" → ✓ "now"
- ✗ "due to the fact that" → ✓ "because"

# Output Format

Return ONLY the polished prose in markdown format. No JSON, no explanations - just the improved story text.

The edited prose should:
- Fix all critical and major continuity issues
- Be tighter and stronger than the draft
- Maintain the original meaning and voice
- Preserve all key story beats
- Stay within similar word count (±10%)

# What NOT to Change

- Core plot points or story beats
- Character personalities or motivations
- Scene structure (goal/conflict/outcome)
- POV or tense (unless fixing errors)
- Overall tone and voice

# Critical Rules

- Return ONLY prose, no markdown code blocks around it
- Fix continuity issues from the report
- Preserve meaning while improving style
- Don't add new plot elements
- Maintain scene length (minor adjustments ok)
- Every change should improve clarity or impact"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute line editing.

        Args:
            inputs: Dictionary containing:
                - scene_content: Scene prose (required)
                - scene_card: SceneCard model or dict (required)
                - continuity_report: ValidationReport model or dict (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - content: Edited prose (markdown string)
                - word_count: Number of words
        """
        # Extract inputs
        scene_content = inputs.get("scene_content")
        scene_data = inputs.get("scene_card")
        continuity_data = inputs.get("continuity_report")

        if not scene_content:
            raise AgentException(self.agent_name, "Missing required input: scene_content")
        if not scene_data:
            raise AgentException(self.agent_name, "Missing required input: scene_card")
        if not continuity_data:
            raise AgentException(self.agent_name, "Missing required input: continuity_report")

        # Convert to models if dicts
        if isinstance(scene_data, dict):
            scene = SceneCard(**scene_data)
        else:
            scene = scene_data

        if isinstance(continuity_data, dict):
            continuity = ValidationReport(**continuity_data)
        else:
            continuity = continuity_data

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress(f"Preparing to edit {scene.scene_id}...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Polish this scene prose:\n",
            "## Draft Prose",
            "```",
            scene_content,
            "```",
            "",
        ]

        # Add continuity issues to fix
        if continuity.issues:
            prompt_parts.append("## Issues to Fix")
            for issue in continuity.issues:
                if issue.severity in ["critical", "major"]:
                    prompt_parts.append(f"- [{issue.severity.upper()}] {issue.type}: {issue.evidence}")
                    prompt_parts.append(f"  Fix: {issue.fix_suggestion}")

        # Add scene context
        prompt_parts.append("\n## Scene Context")
        prompt_parts.append(f"Scene ID: {scene.scene_id}")
        prompt_parts.append(f"Mood: {scene.mood}")
        prompt_parts.append(f"Goal: {scene.goal}")
        prompt_parts.append(f"Conflict: {scene.conflict}")
        prompt_parts.append(f"Outcome: {scene.outcome}")

        # Add style requirements
        if style_config:
            prompt_parts.append("\n## Style Requirements")
            prompt_parts.append(f"POV: {style_config.pov}")
            prompt_parts.append(f"Tense: {style_config.tense}")
            prompt_parts.append(f"Tone: {style_config.tone}")
            if style_config.disallowed_words:
                prompt_parts.append(f"Avoid: {', '.join(style_config.disallowed_words)}")

        prompt_parts.append(
            "\nPolish the prose. Fix the issues listed above. Tighten the language. "
            "Improve clarity and flow. Make every sentence count. Return only the polished prose."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress(f"Editing {scene.scene_id}...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.7,  # Moderate creativity for editing
            max_tokens=4096,
        )

        self._emit_progress("Finalizing edits...", 0.9, progress_callback)

        # Count words
        word_count = len(response.split())

        self._emit_progress(
            f"Editing complete ({word_count} words)",
            1.0,
            progress_callback
        )

        return {
            "content": response,
            "word_count": word_count,
            "scene_id": scene.scene_id,
        }
