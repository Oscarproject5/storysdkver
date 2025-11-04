"""
Grader Agent - Scores scene quality against weighted rubric.
"""

import json
from typing import Any, Dict, Optional, Callable
from novelforge.agents.base import BaseAgent
from novelforge.schemas.scene import SceneCard
from novelforge.schemas.config import RubricConfig
from novelforge.schemas.validation import ValidationReport
from novelforge.schemas.grading import GradeReport
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class GraderAgent(BaseAgent):
    """
    Scores scene quality using weighted rubric criteria.

    Inputs:
        - scene_content: Edited scene prose
        - scene_card: SceneCard for context
        - rubric_config: RubricConfig with weights and threshold
        - continuity_report: ValidationReport from continuity check
        - sensitivity_report: ValidationReport from style check

    Outputs:
        - grade_report: GradeReport with scores and pass/fail
    """

    SYSTEM_PROMPT = """You are the GraderAgent, a specialist in quality assessment and evaluation.

Your role is to score scenes using a weighted rubric and provide constructive feedback.

# Your Responsibilities

1. Score the scene on multiple criteria (0-10 scale each)
2. Apply rubric weights to calculate final score (0-100)
3. Determine pass/fail against threshold
4. Provide specific, actionable feedback for each criterion
5. Give overall assessment and recommendations

# Scoring Criteria

**Clarity (0-10):**
- Prose is easy to understand
- No ambiguous passages
- Sentence structure is sound
- Description is vivid but not confusing

**Stakes (0-10):**
- Goal is clear and meaningful
- Conflict creates tension
- Consequences are apparent
- Reader cares about the outcome

**Pacing (0-10):**
- Scene rhythm matches content
- No dragging or rushing
- Tension builds appropriately
- Scene length feels right

**Continuity (0-10):**
- No timeline contradictions
- Character behavior is consistent
- World rules are followed
- No plot holes

**Voice (0-10):**
- POV character has distinct voice
- Tone matches scene mood
- Narrative voice is consistent
- Style fits genre

**Dialogue (0-10):**
- Characters sound distinct
- Dialogue reveals character
- Dialogue advances plot
- Tags/beats are appropriate

**Description (0-10):**
- Sensory details are vivid
- Not purple prose
- Details serve the story
- Balance of showing vs telling

**Grammar (0-10):**
- Proper grammar and punctuation
- Spelling is correct
- Sentence structure is varied
- No technical errors

# Scoring Guidelines

**10 (Exceptional):** Publishable quality, exemplary execution
**8-9 (Strong):** Very good, minor improvements possible
**6-7 (Good):** Solid work, some areas need attention
**4-5 (Fair):** Acceptable but needs significant revision
**2-3 (Weak):** Major problems, substantial rewrite needed
**0-1 (Poor):** Fundamental issues, start over

# Output Format

Return ONLY a valid JSON object with these exact fields:
{
  "total_score": 82.5,
  "passed": true,
  "scores": [
    {
      "criterion": "clarity",
      "score": 8.5,
      "weight": 15.0,
      "weighted_score": 12.75,
      "feedback": "Specific feedback about clarity..."
    }
  ],
  "overall_feedback": "Comprehensive assessment (50+ characters)"
}

# Calculation

For each criterion:
- Raw score: 0-10
- Weighted score: (raw_score * weight) / 10
- Total score: Sum of all weighted scores
- Passed: total_score >= threshold

# Quality Standards

- Be fair and objective
- Provide specific evidence in feedback
- Balance criticism with recognition
- Feedback should guide improvement
- Consider continuity and sensitivity issues in scoring

# Critical Rules

- Return ONLY valid JSON, no markdown code blocks
- Every criterion must be scored
- Weighted scores must be calculated correctly
- Feedback must be at least 20 characters
- Overall feedback must be at least 50 characters
- Total score must be 0-100"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute scene grading.

        Args:
            inputs: Dictionary containing:
                - scene_content: Scene prose (required)
                - scene_card: SceneCard model or dict (required)
                - rubric_config: RubricConfig (required)
                - continuity_report: ValidationReport model or dict (required)
                - sensitivity_report: ValidationReport model or dict (required)

        Returns:
            Dictionary containing:
                - grade_report: GradeReport model
        """
        # Extract inputs
        scene_content = inputs.get("scene_content")
        scene_data = inputs.get("scene_card")
        rubric_data = inputs.get("rubric_config")
        continuity_data = inputs.get("continuity_report")
        sensitivity_data = inputs.get("sensitivity_report")

        if not scene_content:
            raise AgentException(self.agent_name, "Missing required input: scene_content")
        if not scene_data:
            raise AgentException(self.agent_name, "Missing required input: scene_card")
        if not rubric_data:
            raise AgentException(self.agent_name, "Missing required input: rubric_config")
        if not continuity_data:
            raise AgentException(self.agent_name, "Missing required input: continuity_report")
        if not sensitivity_data:
            raise AgentException(self.agent_name, "Missing required input: sensitivity_report")

        # Convert to models if dicts
        if isinstance(scene_data, dict):
            scene = SceneCard(**scene_data)
        else:
            scene = scene_data

        if isinstance(rubric_data, dict):
            rubric = RubricConfig(**rubric_data)
        else:
            rubric = rubric_data

        if isinstance(continuity_data, dict):
            continuity = ValidationReport(**continuity_data)
        else:
            continuity = continuity_data

        if isinstance(sensitivity_data, dict):
            sensitivity = ValidationReport(**sensitivity_data)
        else:
            sensitivity = sensitivity_data

        self._emit_progress("Preparing to grade scene...", 0.1, progress_callback)

        # Build user prompt
        prompt_parts = [
            "Grade this scene using the weighted rubric:\n",
            "## Scene Prose",
            "```",
            scene_content,
            "```",
            "",
            "## Scene Context",
            f"Scene ID: {scene.scene_id}",
            f"Goal: {scene.goal}",
            f"Conflict: {scene.conflict}",
            f"Outcome: {scene.outcome}",
            f"Mood: {scene.mood}",
            "",
            "## Rubric Weights",
        ]

        for criterion, weight in rubric.weights.items():
            prompt_parts.append(f"- {criterion}: {weight}%")

        prompt_parts.append(f"\n## Pass Threshold: {rubric.pass_threshold}/100")

        # Add validation issues
        continuity_issues = len(continuity.issues)
        sensitivity_issues = len(sensitivity.issues)

        prompt_parts.append("\n## Validation Results")
        prompt_parts.append(f"Continuity issues: {continuity_issues}")
        prompt_parts.append(f"Style issues: {sensitivity_issues}")

        if continuity.issues:
            prompt_parts.append("\nContinuity issues (consider in scoring):")
            for issue in continuity.issues[:5]:
                prompt_parts.append(f"- [{issue.severity}] {issue.type}: {issue.evidence[:100]}")

        if sensitivity.issues:
            prompt_parts.append("\nStyle issues (consider in scoring):")
            for issue in sensitivity.issues[:5]:
                prompt_parts.append(f"- [{issue.severity}] {issue.type}: {issue.evidence[:100]}")

        prompt_parts.append(
            "\nScore the scene on each criterion (0-10). "
            "Calculate weighted scores. Provide specific feedback. "
            "Determine if it passes the threshold."
        )

        user_prompt_text = "\n".join(prompt_parts)

        self._emit_progress("Evaluating scene quality...", 0.3, progress_callback)

        # Call Claude
        response = await self._call_claude(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt_text,
            temperature=0.3,  # Low temperature for objective grading
            max_tokens=3000,
        )

        self._emit_progress("Parsing grade report...", 0.9, progress_callback)

        # Parse JSON response
        try:
            report_data = json.loads(response)
            report = GradeReport(**report_data)
        except json.JSONDecodeError as e:
            raise AgentException(
                self.agent_name,
                f"Failed to parse grade report JSON: {str(e)}",
                details={"response": response[:500]},
            ) from e
        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Failed to validate grade report: {str(e)}",
                details={"response": response[:500]},
            ) from e

        status = "PASSED" if report.passed else "FAILED"
        self._emit_progress(
            f"Grading complete: {report.total_score:.1f}/100 ({status})",
            1.0,
            progress_callback
        )

        return {"grade_report": report.model_dump()}
