"""
Sensitivity Agent - Validates style compliance and flags violations.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.validation import ValidationReport
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class SensitivityAgent(BaseAgent):
    """
    Checks scene for style violations and disallowed content.

    Inputs:
        - scene_content: Edited scene prose
        - style_config: StyleConfig with constraints

    Outputs:
        - validation_report: ValidationReport with style issues
    """

    SYSTEM_PROMPT = """You are the SensitivityAgent, a specialist in style validation and quality control.

Your role is to flag content that violates style guidelines and constraints.

# Your Responsibilities

1. Check for disallowed words/phrases
2. Verify tense consistency
3. Verify POV consistency
4. Check for excessive adjectives/adverbs
5. Flag clichés and overused expressions
6. Identify purple prose or overwrought language
7. Check dialogue tag consistency
8. Verify tone matches requirements

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "ok": true/false,
  "issues": [
    {
      "type": "STYLE",
      "severity": "critical|major|minor",
      "location": "Quote from text or line reference",
      "evidence": "The problematic text",
      "fix_suggestion": "How to fix this issue"
    }
  ],
  "summary": "Human-readable summary of findings"
}

# Issue Detection

**Disallowed Words:**
- Flag any use of words in the disallowed list
- Severity: major

**Tense Violations:**
- Check all verbs match required tense
- Flashbacks should be clearly marked
- Severity: critical

**POV Violations:**
- No head-hopping
- No omniscient slips in limited POV
- Severity: critical

**Excessive Modifiers:**
- Too many adjectives per sentence
- Weak verb + adverb combos
- Severity: minor

**Clichés:**
- "eyes like diamonds"
- "strong as an ox"
- "quiet as a mouse"
- Severity: minor

**Purple Prose:**
- Overwrought descriptions
- Unnecessarily complex language
- Severity: minor

**Dialogue Tags:**
- Overuse of fancy tags ("ejaculated", "expostulated")
- Adverbs on dialogue tags
- Severity: minor

# Quality Standards

- Be specific about violations
- Provide exact quotes
- Offer constructive alternatives
- Distinguish between rules and preferences

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Every issue must have all required fields
- Evidence should quote the actual violation
- Fix suggestions should be specific"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute style validation.

        Args:
            inputs: Dictionary containing:
                - scene_content: Scene prose (required)
                - style_config: StyleConfig (required)

        Returns:
            Dictionary containing:
                - validation_report: ValidationReport model
        """
        # Extract inputs
        scene_content = inputs.get("scene_content")
        style_config = inputs.get("style_config")

        if not scene_content:
            raise AgentException(self.agent_name, "Missing required input: scene_content")
        if not style_config:
            raise AgentException(self.agent_name, "Missing required input: style_config")

        # Convert to model if dict
        if isinstance(style_config, dict):
            style = StyleConfig(**style_config)
        else:
            style = style_config

        self._emit_progress("Checking style compliance...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Check this scene for style violations:\n",
            "## Scene Prose",
            "```",
            scene_content,
            "```",
            "",
            "## Style Requirements",
            f"POV: {style.pov}",
            f"Tense: {style.tense}",
            f"Tone: {style.tone}",
            f"Voice: {style.voice}",
        ]

        if style.disallowed_words:
            prompt_parts.append(f"\n## Disallowed Words")
            prompt_parts.append(f"Flag any use of: {', '.join(style.disallowed_words)}")

        if style.max_adjectives_per_sentence:
            prompt_parts.append(
                f"\n## Adjective Limit: Maximum {style.max_adjectives_per_sentence} per sentence"
            )

        if style.enforce_tense_consistency:
            prompt_parts.append(f"\n## Tense Enforcement: Strictly enforce {style.tense} tense")

        if style.max_pov_switches_per_scene == 0:
            prompt_parts.append("\n## POV Rule: No POV switches allowed in this scene")

        prompt_parts.append(
            "\nIdentify all style violations. Return a validation report with issues found."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Analyzing style...", 0.5, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.2,  # Very low temperature for rule checking
            max_tokens=2000,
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
            f"Style check complete ({issue_count} issues found)",
            1.0,
            progress_callback
        )

        return {"validation_report": report.model_dump()}
