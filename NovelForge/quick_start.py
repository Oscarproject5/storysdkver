#!/usr/bin/env python3
"""
NovelForge Quick Start Script
Simple interface to generate a novel using Claude Code.
"""

import sys
import os


def print_banner():
    print("\n" + "="*80)
    print("  NOVELFORGE - Automated Novel Generation")
    print("  Using Claude Code Sub-Agents")
    print("="*80 + "\n")


def print_instructions():
    print("""
HOW TO USE NOVELFORGE WITH CLAUDE CODE:

1. Make sure you're running this from within Claude Code
2. Provide a story prompt when asked
3. Claude Code will coordinate all sub-agents automatically
4. Monitor progress in the artifacts/ directory
5. Find your completed novel in artifacts/[job_id]/manuscript/

EXAMPLE PROMPTS:
- "A detective story set in Victorian London with supernatural elements"
- "A memory thief discovers she's been stealing her own past"
- "A space station murder mystery where the killer might be an AI"
- "A romance between a time traveler and a historian"

Press Ctrl+C at any time to exit.
""")


def get_user_input():
    print("\nWhat kind of novel would you like to generate?")
    print("(Describe the premise, genre, themes, or setting)\n")

    prompt = input("Your prompt: ").strip()

    if not prompt:
        print("\n[!] No prompt provided. Using default concept generator.")
        prompt = "Generate a compelling original novel concept"

    return prompt


def generate_novel_instructions(prompt: str, job_id: str):
    """Generate instructions for Claude Code to execute"""

    instructions = f"""
================================================================================
INSTRUCTIONS FOR CLAUDE CODE
================================================================================

Please use the NovelForge system to generate a novel.

USER PROMPT: {prompt}
JOB ID: {job_id}

EXECUTION STEPS:

1. Initialize the orchestrator:
   ```python
   from orchestrator.orchestrator import NovelForgeOrchestrator
   orchestrator = NovelForgeOrchestrator(job_id="{job_id}")
   ```

2. Run CONCEPT stage:
   - Invoke concept-agent sub-agent
   - Pass user prompt: "{prompt}"
   - Save output to artifacts/{job_id}/concept.json

3. Run WORLDCAST stage:
   - Invoke worldcast-agent sub-agent
   - Input: concept.json
   - Save output to artifacts/{job_id}/worldcast.json

4. Run PLOT stage:
   - Invoke plotarchitect-agent sub-agent
   - Input: concept.json + worldcast.json
   - Save output to artifacts/{job_id}/plot.json

5. Run SCENES stage:
   - Invoke sceneplanner-agent sub-agent
   - Input: plot.json + worldcast.json
   - Save output to artifacts/{job_id}/scenes.json

6. For EACH scene in scenes.json:
   a. DRAFT: Invoke draft-agent → save draft file
   b. CONTINUITY: Invoke continuity-agent → get report
   c. EDIT: Invoke lineeditor-agent → save edited file
   d. SENSITIVITY: Invoke sensitivity-agent → get report
   e. GRADE: Invoke grader-agent → get score
   f. If score < 78 and revisions < 3:
      - Increment revision count
      - Loop back to CONTINUITY
   g. If score >= 78 or revisions >= 3:
      - Move to next scene

7. Run PACKAGE stage:
   - Invoke packager-agent sub-agent
   - Input: All approved scene files + concept + worldcast
   - Generate final manuscript bundle

8. Report completion:
   - Display manuscript location
   - Show statistics
   - Provide download link

================================================================================
MONITORING PROGRESS
================================================================================

You can monitor progress by checking:
- artifacts/{job_id}/workflow_state.json (current state)
- artifacts/{job_id}/reports/*_grade.json (scene scores)
- artifacts/{job_id}/drafts/ (generated scenes)

The complete manuscript will be in:
- artifacts/{job_id}/manuscript/

================================================================================
ESTIMATED TIME
================================================================================

For a typical 20-chapter, 80,000-word novel:
- Concept: ~1 minute
- WorldCast: ~2 minutes
- Plot: ~2 minutes
- Scenes: ~2 minutes
- Drafting all scenes: ~45-60 minutes (47 scenes × ~1 min each)
- Quality checking: ~20-30 minutes
- Packaging: ~1 minute

Total: Approximately 1-1.5 hours

================================================================================

Ready to begin? Claude Code will now start the workflow.
"""

    return instructions


def main():
    print_banner()

    # Check if running in Claude Code
    if 'ANTHROPIC_ENVIRONMENT' not in os.environ:
        print("[!] This script should be run from within Claude Code.")
        print("[!] For best results, open this project in Claude Code and run there.\n")

    print_instructions()

    try:
        prompt = get_user_input()

        # Generate unique job ID
        import time
        job_id = f"novel_{int(time.time())}"

        print("\n" + "="*80)
        print(f"Generating instructions for novel generation...")
        print(f"Job ID: {job_id}")
        print("="*80 + "\n")

        instructions = generate_novel_instructions(prompt, job_id)

        print(instructions)

        print("\n" + "="*80)
        print("Copy the instructions above and provide them to Claude Code,")
        print("or save this output to pass to the orchestrator.")
        print("="*80 + "\n")

        # Offer to save instructions
        save = input("Save instructions to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = f"instructions_{job_id}.txt"
            with open(filename, 'w') as f:
                f.write(instructions)
            print(f"\n✓ Instructions saved to: {filename}")
            print(f"  Pass this file to Claude Code to begin generation.\n")

    except KeyboardInterrupt:
        print("\n\n[!] Cancelled by user.\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
