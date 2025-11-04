#!/usr/bin/env python3
"""
NovelForge Main Runner
Demonstrates the complete workflow using Claude Code sub-agents via Task tool.

This script shows how a Claude Code main instance would orchestrate the sub-agents.
In practice, this logic would be executed by Claude Code itself.
"""

import json
import os
import sys
from orchestrator.orchestrator import NovelForgeOrchestrator, State


def print_stage(stage_name: str):
    """Pretty print stage header"""
    print("\n" + "="*80)
    print(f"  {stage_name}")
    print("="*80 + "\n")


def print_task_instruction(task_info: dict):
    """Print instructions for Claude Code to execute"""
    print("[INSTRUCTION FOR CLAUDE CODE]")
    print(f"Use the Task tool to invoke: {task_info['agent']}")
    print(f"Description: {task_info['description']}")
    print(f"\nPrompt to pass:")
    print("-" * 80)
    print(task_info['prompt'])
    print("-" * 80)
    if 'output_file' in task_info:
        print(f"\nSave output to: {task_info['output_file']}")
    print()


def run_full_workflow(job_id: str, user_prompt: str = ""):
    """
    Run the complete NovelForge workflow.

    This demonstrates the pattern - in practice, Claude Code would execute this.
    """

    print_stage("INITIALIZING NOVELFORGE")
    print(f"Job ID: {job_id}")
    print(f"User Prompt: {user_prompt or '(none - generate original concept)'}")

    orchestrator = NovelForgeOrchestrator(job_id=job_id)

    # =========================================================================
    # STAGE 1: CONCEPT GENERATION
    # =========================================================================
    print_stage("STAGE 1: CONCEPT GENERATION")
    task = orchestrator.run_concept_stage(user_prompt=user_prompt)
    print_task_instruction(task)

    print("[WAITING] Claude Code executes concept-agent task...")
    print("[RESULT] concept.json saved\n")

    # In real execution, Claude Code would use Task tool and save the result
    # For this example, we'll note where files would be created
    concept_file = task['output_file']

    # =========================================================================
    # STAGE 2: WORLD BUILDING
    # =========================================================================
    print_stage("STAGE 2: WORLD & CAST BUILDING")
    task = orchestrator.run_worldcast_stage(concept_file=concept_file)
    print_task_instruction(task)

    print("[WAITING] Claude Code executes worldcast-agent task...")
    print("[RESULT] worldcast.json saved\n")

    worldcast_file = task['output_file']

    # =========================================================================
    # STAGE 3: PLOT ARCHITECTURE
    # =========================================================================
    print_stage("STAGE 3: PLOT ARCHITECTURE")
    task = orchestrator.run_plot_stage(concept_file=concept_file,
                                       worldcast_file=worldcast_file)
    print_task_instruction(task)

    print("[WAITING] Claude Code executes plotarchitect-agent task...")
    print("[RESULT] plot.json saved\n")

    plot_file = task['output_file']

    # =========================================================================
    # STAGE 4: SCENE PLANNING
    # =========================================================================
    print_stage("STAGE 4: SCENE PLANNING")
    task = orchestrator.run_sceneplanner_stage(plot_file=plot_file,
                                              worldcast_file=worldcast_file)
    print_task_instruction(task)

    print("[WAITING] Claude Code executes sceneplanner-agent task...")
    print("[RESULT] scenes.json saved\n")

    scenes_file = task['output_file']

    # =========================================================================
    # STAGE 5-9: SCENE PROCESSING LOOP
    # =========================================================================
    print_stage("STAGES 5-9: SCENE PROCESSING (DRAFT → CONTINUITY → EDIT → GRADE)")
    print("For each scene, the workflow is:\n")
    print("1. DRAFT: Write initial prose")
    print("2. CONTINUITY: Check for contradictions")
    print("3. EDIT: Polish prose")
    print("4. SENSITIVITY: Check style compliance")
    print("5. GRADE: Score against rubric")
    print("6. If score < 78 and revisions < 3: Loop back to CONTINUITY")
    print("7. If score >= 78 or max revisions reached: Move to next scene\n")

    # Example for one scene
    print("─" * 80)
    print("EXAMPLE: Processing scene_001_001")
    print("─" * 80)

    # Simulated scene card
    example_scene = {
        "scene_id": "scene_001_001",
        "chapter": 1,
        "scene_number": 1,
        "pov_character_id": "char_001",
        "location_id": "loc_001",
        "goal": "Example goal",
        "conflict": "Example conflict",
        "outcome": "Example outcome"
    }

    # Simulated worldcast data
    example_worldcast = {"characters": [], "locations": []}

    # DRAFT
    print("\n[DRAFT STAGE]")
    task = orchestrator.run_draft_stage(scene_card=example_scene,
                                       worldcast_data=example_worldcast)
    print(f"Task: {task['description']}")
    print(f"Output: {task['output_file']}")

    # CONTINUITY
    print("\n[CONTINUITY STAGE]")
    task = orchestrator.run_continuity_stage(
        scene_id="scene_001_001",
        draft_file=f"{orchestrator.artifacts_dir}/drafts/scene_001_001_draft.md",
        scene_card=example_scene,
        worldcast_data=example_worldcast
    )
    print(f"Task: {task['description']}")
    print(f"Output: {task['output_file']}")

    # EDIT
    print("\n[EDIT STAGE]")
    example_continuity = {"ok": True, "issues": []}
    task = orchestrator.run_edit_stage(
        scene_id="scene_001_001",
        draft_file=f"{orchestrator.artifacts_dir}/drafts/scene_001_001_draft.md",
        continuity_report=example_continuity,
        scene_card=example_scene
    )
    print(f"Task: {task['description']}")
    print(f"Output: {task['output_file']}")

    # SENSITIVITY
    print("\n[SENSITIVITY STAGE]")
    task = orchestrator.run_sensitivity_stage(
        scene_id="scene_001_001",
        edited_file=f"{orchestrator.artifacts_dir}/drafts/scene_001_001_edited.md"
    )
    print(f"Task: {task['description']}")
    print(f"Output: {task['output_file']}")

    # GRADE
    print("\n[GRADE STAGE]")
    example_sensitivity = {"ok": True, "issues": []}
    task = orchestrator.run_grade_stage(
        scene_id="scene_001_001",
        edited_file=f"{orchestrator.artifacts_dir}/drafts/scene_001_001_edited.md",
        continuity_report=example_continuity,
        sensitivity_report=example_sensitivity,
        scene_card=example_scene
    )
    print(f"Task: {task['description']}")
    print(f"Output: {task['output_file']}")

    print("\n[GRADE EVALUATION]")
    print("If grade_report['passed'] == False and revisions < 3:")
    print("  → Loop back to CONTINUITY with fixes")
    print("If grade_report['passed'] == True:")
    print("  → Scene complete, move to next scene")
    print()

    print("─" * 80)
    print("This pattern repeats for ALL scenes in scenes.json")
    print("─" * 80)

    # =========================================================================
    # STAGE 10: PACKAGING
    # =========================================================================
    print_stage("STAGE 10: FINAL PACKAGING")
    print("Once all scenes are graded and approved...\n")

    example_scene_files = [
        f"{orchestrator.artifacts_dir}/drafts/scene_001_001_edited.md",
        f"{orchestrator.artifacts_dir}/drafts/scene_001_002_edited.md",
        # ... etc
    ]

    task = orchestrator.run_package_stage(
        concept_file=concept_file,
        worldcast_file=worldcast_file,
        all_scene_files=example_scene_files
    )

    print(f"Task: {task['description']}")
    print(f"Output directory: {task['output_dir']}")
    print("\nPackager creates:")
    print("  - Complete manuscript (Markdown)")
    print("  - Metadata (JSON)")
    print("  - Story bible reference (Markdown)")
    print("  - Packaged bundle (ZIP)")

    # =========================================================================
    # COMPLETE
    # =========================================================================
    print_stage("WORKFLOW COMPLETE")
    print(f"Novel generation complete for job: {job_id}")
    print(f"Artifacts saved to: {orchestrator.artifacts_dir}")
    print("\nGenerated files:")
    print("  ✓ concept.json")
    print("  ✓ worldcast.json")
    print("  ✓ plot.json")
    print("  ✓ scenes.json")
    print("  ✓ [N] scene draft files")
    print("  ✓ [N] scene edited files")
    print("  ✓ [N] continuity reports")
    print("  ✓ [N] grade reports")
    print("  ✓ Final manuscript package")
    print("\n" + "="*80)


def show_revision_loop_example():
    """Show how the revision loop works"""
    print_stage("REVISION LOOP EXAMPLE")

    print("""
The revision loop ensures quality by re-processing failed scenes:

SCENARIO: scene_003_002 scores 72/100 (below 78 threshold)

1. Check revision count: current = 0, max = 3
2. Revision allowed → increment count to 1
3. Re-run pipeline:
   - CONTINUITY: Check for issues
   - EDIT: Fix issues found by continuity
   - SENSITIVITY: Verify style compliance
   - GRADE: Score again

4. If new score >= 78: ✓ Scene passes
5. If new score < 78 and count < 3: Loop again
6. If count >= 3: ✗ Accept scene (log warning)

This ensures:
- Bad scenes get multiple chances to improve
- Workflow doesn't get stuck in infinite loops
- Quality threshold is enforced but pragmatic
""")


def main():
    """Main entry point"""
    print("\n")
    print("╔" + "═"*78 + "╗")
    print("║" + " "*20 + "NOVELFORGE WORKFLOW DEMONSTRATION" + " "*25 + "║")
    print("║" + " "*78 + "║")
    print("║" + "  Automated Novel Generation using Claude Code Sub-Agents" + " "*18 + "║")
    print("╚" + "═"*78 + "╝")

    if len(sys.argv) > 1 and sys.argv[1] == "--revision":
        show_revision_loop_example()
        return

    job_id = "demo_001"
    user_prompt = "A memory thief discovers she's been stealing her own past"

    print("\nThis demonstrates the NovelForge workflow pattern.")
    print("In production, Claude Code would execute these Task tool calls.\n")

    input("Press Enter to begin workflow demonstration...")

    run_full_workflow(job_id=job_id, user_prompt=user_prompt)

    print("\n\nTo see revision loop example, run:")
    print("  python run_novelforge.py --revision")


if __name__ == "__main__":
    main()
