"""
NovelForge Orchestrator
Main state machine that coordinates all sub-agents via Claude Code Task tool.

This orchestrator manages the workflow from concept to packaged manuscript,
invoking sub-agents in the correct sequence and handling revision loops.
"""

import json
import os
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
import yaml


class State(Enum):
    """Workflow states"""
    INIT = "init"
    STYLE_EXTRACTION = "style_extraction"
    CONCEPT = "concept"
    WORLD_CAST = "world_cast"
    PLOT = "plot"
    SCENES = "scenes"
    DRAFT = "draft"
    CONTINUITY = "continuity"
    EDIT = "edit"
    SENSITIVITY = "sensitivity"
    GRADE = "grade"
    PACKAGE = "package"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class WorkflowState:
    """Current state of the workflow"""
    current_state: State
    job_id: str
    iteration: int
    artifacts_dir: str
    concept_file: Optional[str] = None
    worldcast_file: Optional[str] = None
    plot_file: Optional[str] = None
    scenes_file: Optional[str] = None
    current_scene_id: Optional[str] = None
    draft_files: Dict[str, str] = None  # scene_id -> file path
    continuity_reports: Dict[str, str] = None
    edited_files: Dict[str, str] = None
    grade_reports: Dict[str, str] = None
    revision_count: Dict[str, int] = None  # scene_id -> number of revisions
    max_revisions: int = 3
    pass_threshold: float = 78.0

    def __post_init__(self):
        if self.draft_files is None:
            self.draft_files = {}
        if self.continuity_reports is None:
            self.continuity_reports = {}
        if self.edited_files is None:
            self.edited_files = {}
        if self.grade_reports is None:
            self.grade_reports = {}
        if self.revision_count is None:
            self.revision_count = {}


class NovelForgeOrchestrator:
    """
    Main orchestrator for NovelForge workflow.

    This class manages the state machine and invokes Claude Code sub-agents
    using the Task tool pattern.
    """

    def __init__(self, job_id: str, config_dir: str = "./configs", use_extracted_style: bool = False):
        self.job_id = job_id
        self.artifacts_dir = f"./artifacts/{job_id}"
        self.config_dir = config_dir
        self.use_extracted_style = use_extracted_style

        # Create artifacts directory
        os.makedirs(self.artifacts_dir, exist_ok=True)
        os.makedirs(f"{self.artifacts_dir}/drafts", exist_ok=True)
        os.makedirs(f"{self.artifacts_dir}/reports", exist_ok=True)

        # Load configs
        # Check if extracted style exists and should be used
        extracted_style_path = f"{self.artifacts_dir}/style_extracted.json"
        if use_extracted_style and os.path.exists(extracted_style_path):
            with open(extracted_style_path, 'r') as f:
                self.style_config = json.load(f)
        else:
            self.style_config = self._load_yaml(f"{config_dir}/style.yaml")

        self.rubric_config = self._load_yaml(f"{config_dir}/rubric.yaml")

        # Initialize state
        self.state = WorkflowState(
            current_state=State.INIT,
            job_id=job_id,
            iteration=0,
            artifacts_dir=self.artifacts_dir,
            max_revisions=self.rubric_config.get('max_revision_loops', 3),
            pass_threshold=self.rubric_config.get('pass_threshold', 78.0)
        )

        self._save_state()

    def _load_yaml(self, path: str) -> dict:
        """Load YAML configuration file"""
        with open(path, 'r') as f:
            return yaml.safe_load(f)

    def _save_state(self):
        """Persist workflow state"""
        state_file = f"{self.artifacts_dir}/workflow_state.json"
        with open(state_file, 'w') as f:
            json.dump(asdict(self.state), f, indent=2, default=str)

    def _load_state(self):
        """Load workflow state"""
        state_file = f"{self.artifacts_dir}/workflow_state.json"
        if os.path.exists(state_file):
            with open(state_file, 'r') as f:
                data = json.load(f)
                self.state = WorkflowState(**data)

    def _transition_to(self, new_state: State):
        """Transition to new state"""
        print(f"[Orchestrator] Transitioning: {self.state.current_state.value} → {new_state.value}")
        self.state.current_state = new_state
        self.state.iteration += 1
        self._save_state()

    def get_task_prompt(self, agent_name: str, inputs: Dict[str, Any]) -> str:
        """
        Generate the prompt to pass to Claude Code Task tool for a specific agent.

        Args:
            agent_name: Name of the sub-agent (concept, worldcast, etc.)
            inputs: Dictionary of inputs to provide to the agent

        Returns:
            Formatted prompt string to pass to Task tool
        """

        # Read the agent configuration
        agent_file = f"./.claude/agents/{agent_name}.md"

        prompt_parts = [
            f"Invoke the {agent_name}-agent sub-agent.",
            "",
            "INPUTS:"
        ]

        # Add inputs
        for key, value in inputs.items():
            if isinstance(value, dict) or isinstance(value, list):
                value_str = json.dumps(value, indent=2)
            else:
                value_str = str(value)
            prompt_parts.append(f"\n{key}:")
            prompt_parts.append(value_str)

        prompt_parts.extend([
            "",
            f"The agent configuration is in {agent_file}.",
            "Follow the agent's instructions precisely and return the output in the specified format."
        ])

        return "\n".join(prompt_parts)

    def run_style_extraction_stage(self, example_text: str, user_notes: str = "") -> Dict[str, Any]:
        """
        Stage 0 (Optional): Extract style from example text

        This stage analyzes a user-provided example (e.g., chapter from favorite novel)
        and extracts comprehensive style patterns to guide novel generation.

        Args:
            example_text: The example text to analyze (can be file path or direct text)
            user_notes: Optional user description of what they like about the style

        Returns: Task invocation details for Claude Code
        """
        self._transition_to(State.STYLE_EXTRACTION)

        # Check if example_text is a file path
        if os.path.exists(example_text):
            with open(example_text, 'r', encoding='utf-8') as f:
                text_content = f.read()
        else:
            text_content = example_text

        inputs = {
            "example_text": text_content,
            "user_notes": user_notes or "No specific notes provided",
            "word_count": len(text_content.split())
        }

        task_prompt = self.get_task_prompt("style-analyzer", inputs)

        return {
            "agent": "style-analyzer-agent",
            "description": "Extract style from example",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/style_extracted.json"
        }

    def run_concept_stage(self, user_prompt: str = "") -> Dict[str, Any]:
        """
        Stage 1: Generate concept

        Returns: Task invocation details for Claude Code
        """
        self._transition_to(State.CONCEPT)

        inputs = {
            "user_prompt": user_prompt or "Generate a compelling novel concept",
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("concept", inputs)

        return {
            "agent": "concept-agent",
            "description": "Generate novel concept",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/concept.json"
        }

    def run_worldcast_stage(self, concept_file: str) -> Dict[str, Any]:
        """
        Stage 2: Build story bible
        """
        self._transition_to(State.WORLD_CAST)

        with open(concept_file, 'r') as f:
            concept_data = json.load(f)

        inputs = {
            "concept": concept_data,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("worldcast", inputs)

        return {
            "agent": "worldcast-agent",
            "description": "Build story bible",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/worldcast.json"
        }

    def run_plot_stage(self, concept_file: str, worldcast_file: str) -> Dict[str, Any]:
        """
        Stage 3: Create plot outline
        """
        self._transition_to(State.PLOT)

        with open(concept_file, 'r') as f:
            concept_data = json.load(f)
        with open(worldcast_file, 'r') as f:
            worldcast_data = json.load(f)

        inputs = {
            "concept": concept_data,
            "worldcast": worldcast_data,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("plotarchitect", inputs)

        return {
            "agent": "plotarchitect-agent",
            "description": "Create plot outline",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/plot.json"
        }

    def run_sceneplanner_stage(self, plot_file: str, worldcast_file: str) -> Dict[str, Any]:
        """
        Stage 4: Generate scene cards
        """
        self._transition_to(State.SCENES)

        with open(plot_file, 'r') as f:
            plot_data = json.load(f)
        with open(worldcast_file, 'r') as f:
            worldcast_data = json.load(f)

        inputs = {
            "plot": plot_data,
            "worldcast": worldcast_data,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("sceneplanner", inputs)

        return {
            "agent": "sceneplanner-agent",
            "description": "Generate scene cards",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/scenes.json"
        }

    def run_draft_stage(self, scene_card: dict, worldcast_data: dict) -> Dict[str, Any]:
        """
        Stage 5: Draft a scene
        """
        self._transition_to(State.DRAFT)

        scene_id = scene_card['scene_id']

        inputs = {
            "scene_card": scene_card,
            "worldcast": worldcast_data,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("draft", inputs)

        return {
            "agent": "draft-agent",
            "description": f"Draft scene {scene_id}",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/drafts/{scene_id}_draft.md"
        }

    def run_continuity_stage(self, scene_id: str, draft_file: str,
                            scene_card: dict, worldcast_data: dict) -> Dict[str, Any]:
        """
        Stage 6: Check continuity
        """
        self._transition_to(State.CONTINUITY)

        with open(draft_file, 'r') as f:
            scene_content = f.read()

        inputs = {
            "scene_content": scene_content,
            "scene_card": scene_card,
            "worldcast": worldcast_data,
            "style_config_path": f"{self.config_dir}/style.yaml"
        }

        task_prompt = self.get_task_prompt("continuity", inputs)

        return {
            "agent": "continuity-agent",
            "description": f"Check continuity for {scene_id}",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/reports/{scene_id}_continuity.json"
        }

    def run_edit_stage(self, scene_id: str, draft_file: str,
                      continuity_report: dict, scene_card: dict) -> Dict[str, Any]:
        """
        Stage 7: Line edit
        """
        self._transition_to(State.EDIT)

        with open(draft_file, 'r') as f:
            scene_content = f.read()

        inputs = {
            "scene_content": scene_content,
            "scene_card": scene_card,
            "continuity_report": continuity_report,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("lineeditor", inputs)

        return {
            "agent": "lineeditor-agent",
            "description": f"Edit scene {scene_id}",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/drafts/{scene_id}_edited.md"
        }

    def run_sensitivity_stage(self, scene_id: str, edited_file: str) -> Dict[str, Any]:
        """
        Stage 8: Check style compliance
        """
        self._transition_to(State.SENSITIVITY)

        with open(edited_file, 'r') as f:
            scene_content = f.read()

        inputs = {
            "scene_content": scene_content,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("sensitivity", inputs)

        return {
            "agent": "sensitivity-agent",
            "description": f"Check style for {scene_id}",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/reports/{scene_id}_sensitivity.json"
        }

    def run_grade_stage(self, scene_id: str, edited_file: str,
                       continuity_report: dict, sensitivity_report: dict,
                       scene_card: dict) -> Dict[str, Any]:
        """
        Stage 9: Grade scene quality
        """
        self._transition_to(State.GRADE)

        with open(edited_file, 'r') as f:
            scene_content = f.read()

        inputs = {
            "scene_content": scene_content,
            "scene_card": scene_card,
            "rubric_config": self.rubric_config,
            "continuity_report": continuity_report,
            "sensitivity_report": sensitivity_report
        }

        task_prompt = self.get_task_prompt("grader", inputs)

        return {
            "agent": "grader-agent",
            "description": f"Grade scene {scene_id}",
            "prompt": task_prompt,
            "output_file": f"{self.artifacts_dir}/reports/{scene_id}_grade.json"
        }

    def run_package_stage(self, concept_file: str, worldcast_file: str,
                         all_scene_files: list) -> Dict[str, Any]:
        """
        Stage 10: Package final manuscript
        """
        self._transition_to(State.PACKAGE)

        with open(concept_file, 'r') as f:
            concept_data = json.load(f)
        with open(worldcast_file, 'r') as f:
            worldcast_data = json.load(f)

        inputs = {
            "concept": concept_data,
            "worldcast": worldcast_data,
            "scene_files": all_scene_files,
            "style_config": self.style_config
        }

        task_prompt = self.get_task_prompt("packager", inputs)

        return {
            "agent": "packager-agent",
            "description": "Package final manuscript",
            "prompt": task_prompt,
            "output_dir": f"{self.artifacts_dir}/manuscript"
        }

    def should_revise_scene(self, scene_id: str, grade_report: dict) -> bool:
        """
        Determine if scene needs revision based on grade.

        Returns: True if scene should be revised (and hasn't hit max revisions)
        """
        if grade_report.get('passed', False):
            return False

        revision_count = self.state.revision_count.get(scene_id, 0)

        if revision_count >= self.state.max_revisions:
            print(f"[Warning] Scene {scene_id} failed but hit max revisions ({revision_count})")
            return False

        return True

    def increment_revision_count(self, scene_id: str):
        """Increment revision counter for a scene"""
        if scene_id not in self.state.revision_count:
            self.state.revision_count[scene_id] = 0
        self.state.revision_count[scene_id] += 1
        self._save_state()


# Example usage documentation
USAGE_EXAMPLE = """
# NovelForge Orchestrator Usage

The orchestrator manages the workflow by generating task prompts for Claude Code sub-agents.

## Basic Workflow

```python
from orchestrator import NovelForgeOrchestrator
import json

# Initialize
orchestrator = NovelForgeOrchestrator(job_id="novel_001")

# Stage 1: Concept
task = orchestrator.run_concept_stage(user_prompt="A detective story in Victorian London")
# Pass task['prompt'] to Claude Code Task tool with agent concept-agent
# Save output to task['output_file']

# Stage 2: WorldCast
task = orchestrator.run_worldcast_stage(concept_file="./artifacts/novel_001/concept.json")
# Pass task['prompt'] to Claude Code Task tool with agent worldcast-agent
# Save output to task['output_file']

# Continue through remaining stages...
```

## Revision Loop

```python
# After grading
with open(grade_file, 'r') as f:
    grade_report = json.load(f)

if orchestrator.should_revise_scene(scene_id, grade_report):
    orchestrator.increment_revision_count(scene_id)
    # Re-run continuity, edit, sensitivity, and grade stages
```

## Integration with Claude Code

This orchestrator is designed to be used WITHIN Claude Code. The main Claude Code
instance should:

1. Call orchestrator methods to get task definitions
2. Use the Task tool to invoke sub-agents with the generated prompts
3. Save sub-agent outputs to specified files
4. Continue to next stage based on outputs
"""

if __name__ == "__main__":
    print(USAGE_EXAMPLE)
