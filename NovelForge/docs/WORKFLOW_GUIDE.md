# NovelForge Workflow Guide

This guide explains how to use NovelForge with Claude Code to generate a complete novel.

## Prerequisites

1. **Install Claude Code**: Follow instructions at https://docs.claude.com/en/docs/claude-code/installation
2. **Install Python dependencies**: `pip install -r requirements.txt`
3. **Navigate to NovelForge directory**: `cd NovelForge`

## Step-by-Step Execution

### Method 1: Let Claude Code Orchestrate (Easiest)

Simply ask Claude Code to generate your novel:

```
Prompt: "Generate a novel using the NovelForge system. The novel should be
about a memory thief who discovers she's been stealing her own forgotten past."
```

Claude Code will:
1. Initialize the orchestrator
2. Invoke each sub-agent automatically
3. Handle the revision loops
4. Generate the complete manuscript

### Method 2: Manual Step-by-Step (For Learning)

If you want to understand each stage, follow these steps:

#### Stage 1: Generate Concept

```
Ask Claude Code:

"Use the NovelForge concept-agent to generate a story concept.
User prompt: 'A detective story set in Victorian London with supernatural elements'
Save the output to artifacts/my_novel/concept.json"
```

Expected output: `concept.json` with premise, genre, tone, themes, tagline

#### Stage 2: Build Story Bible

```
Ask Claude Code:

"Use the NovelForge worldcast-agent to build the story bible.
Input the concept from artifacts/my_novel/concept.json
Save the output to artifacts/my_novel/worldcast.json"
```

Expected output: `worldcast.json` with characters, locations, timeline, world rules, glossary

#### Stage 3: Create Plot Outline

```
Ask Claude Code:

"Use the NovelForge plotarchitect-agent to create the plot outline.
Input concept.json and worldcast.json
Save the output to artifacts/my_novel/plot.json"
```

Expected output: `plot.json` with acts, chapters, beats

#### Stage 4: Generate Scene Cards

```
Ask Claude Code:

"Use the NovelForge sceneplanner-agent to generate scene cards.
Input plot.json and worldcast.json
Save the output to artifacts/my_novel/scenes.json"
```

Expected output: `scenes.json` with detailed scene specifications

#### Stage 5-9: Process Each Scene

For each scene in `scenes.json`, run this pipeline:

```
Ask Claude Code:

"Process scene_001_001 through the NovelForge pipeline:
1. Use draft-agent to write the scene
2. Use continuity-agent to check for errors
3. Use lineeditor-agent to polish the prose
4. Use sensitivity-agent to check style compliance
5. Use grader-agent to score the scene

If the score is below 78 and revisions < 3, re-run steps 2-5.
If the score is >= 78, move to the next scene."
```

#### Stage 10: Package Manuscript

```
Ask Claude Code:

"Use the NovelForge packager-agent to compile the final manuscript.
Input all approved scene files from artifacts/my_novel/drafts/
Save to artifacts/my_novel/manuscript/"
```

Expected output: Complete manuscript bundle with metadata and story bible

## Understanding the Revision Loop

When a scene fails grading (score < 78), it enters a revision loop:

```
┌─────────────────────────────────────────┐
│ Scene Score: 72/100 (FAIL)              │
└────────────┬────────────────────────────┘
             │
             ▼
    ┌────────────────────┐
    │ Check Revisions    │
    │ Current: 0         │
    │ Max: 3             │
    └────────┬───────────┘
             │
             ▼ (revisions < 3)
    ┌────────────────────┐
    │ Increment to 1     │
    └────────┬───────────┘
             │
             ▼
    ┌────────────────────┐
    │ CONTINUITY Check   │ ──► Find issues
    └────────┬───────────┘
             │
             ▼
    ┌────────────────────┐
    │ LINE EDIT          │ ──► Fix issues
    └────────┬───────────┘
             │
             ▼
    ┌────────────────────┐
    │ SENSITIVITY Check  │ ──► Verify style
    └────────┬───────────┘
             │
             ▼
    ┌────────────────────┐
    │ GRADE Again        │
    └────────┬───────────┘
             │
             ├─► Score >= 78? → PASS, continue
             │
             └─► Score < 78? → Loop again (if revisions < 3)
                              → Accept anyway (if revisions == 3)
```

## Monitoring Progress

### Check Workflow State

```python
import json

with open("artifacts/my_novel/workflow_state.json", 'r') as f:
    state = json.load(f)
    print(f"Current stage: {state['current_state']}")
    print(f"Iteration: {state['iteration']}")
    print(f"Scenes graded: {len(state['grade_reports'])}")
```

### View Grade Reports

```bash
# See all grades
ls artifacts/my_novel/reports/*_grade.json

# Check specific scene grade
cat artifacts/my_novel/reports/scene_005_002_grade.json | jq '.total_score'
```

### View Continuity Issues

```bash
# See continuity problems
cat artifacts/my_novel/reports/scene_005_002_continuity.json | jq '.issues'
```

## Common Patterns

### Adjusting Quality Standards

If too many scenes are failing:

1. **Lower the threshold**: Edit `configs/rubric.yaml`
   ```yaml
   pass_threshold: 75  # Was 78
   ```

2. **Adjust weights**: Emphasize different criteria
   ```yaml
   weights:
     continuity: 25  # Increase important criteria
     grammar: 3      # Decrease less critical ones
   ```

### Customizing Style

Edit `configs/style.yaml` to match your preferences:

```yaml
narrative:
  pov: "first_person"      # Change POV
  tense: "present"         # Change tense
  tone: "humorous"         # Change tone

constraints:
  disallowed_words:
    - "very"               # Add forbidden words
    - "actually"
```

### Speeding Up Generation

To generate faster (with potentially lower quality):

1. Reduce max revisions: `max_revision_loops: 1`
2. Lower pass threshold: `pass_threshold: 70`
3. Use shorter target length: `target_length: 50000`

### Improving Quality

For higher quality output:

1. Increase max revisions: `max_revision_loops: 5`
2. Raise pass threshold: `pass_threshold: 82`
3. Add stricter validators
4. Expand rubric criteria weights

## Example Session Transcript

```
USER: Generate a sci-fi thriller novel using NovelForge about memory theft

CLAUDE CODE: I'll use the NovelForge system to generate your novel.
Starting with concept generation...

[Invokes concept-agent]
✓ Concept generated: "The Memory Thief"
  Genre: Science Fiction Thriller
  Tagline: "To remember who you are, you must forget everything you know"

[Invokes worldcast-agent]
✓ Story bible created:
  - 8 characters
  - 12 locations
  - 45-day timeline
  - Memory extraction world rules

[Invokes plotarchitect-agent]
✓ Plot outlined:
  - 3 acts
  - 20 chapters
  - 68 beats
  - ~82,000 words estimated

[Invokes sceneplanner-agent]
✓ Scene cards generated: 47 scenes

[Processing scenes 1/47...]
✓ Draft: scene_001_001 (2,834 words)
✓ Continuity: PASS (0 issues)
✓ Edit: Polished
✓ Sensitivity: PASS (0 style violations)
✓ Grade: 84/100 ✓ PASS

[Processing scenes 2/47...]
✓ Draft: scene_001_002 (2,156 words)
! Continuity: 2 minor issues found
✓ Edit: Issues fixed
✓ Sensitivity: PASS
✓ Grade: 81/100 ✓ PASS

[... continues for all 47 scenes ...]

[Packaging manuscript...]
✓ Manuscript compiled: 83,247 words
✓ Metadata generated
✓ Story bible reference created
✓ Package created: THE_MEMORY_THIEF_package.zip

COMPLETE! Novel "The Memory Thief" generated successfully.
Location: artifacts/novel_001/manuscript/
```

## Troubleshooting

### Scene Won't Pass After 3 Revisions

**What to do**:
1. Review the grade report: `cat artifacts/.../scene_XXX_grade.json`
2. Check which criteria are scoring low
3. Manually review the scene prose
4. If needed, manually edit and re-grade
5. Or adjust rubric to be more forgiving

### Continuity Errors Keep Appearing

**What to do**:
1. Check the story bible for contradictions in `worldcast.json`
2. Review timeline for logical issues
3. Verify character facts are consistent
4. Manually fix story bible if needed
5. Re-run affected scenes

### Agent Not Responding

**What to do**:
1. Verify agent file exists: `ls .claude/agents/[agent].md`
2. Check Claude Code connection
3. Review orchestrator state: `cat artifacts/.../workflow_state.json`
4. Restart from last successful stage

## Advanced Usage

### Parallel Scene Processing

For faster generation, process multiple scenes in parallel:

```
Ask Claude Code:

"Process scenes 1-5 in parallel using NovelForge draft-agent.
Then process continuity checks in parallel.
Then edit in parallel.
Grade each sequentially."
```

### Custom Validators

Add your own validation logic:

```python
# In validators/validators.py
class CustomValidator:
    def validate(self, content, context):
        # Your validation logic
        pass
```

### Multi-Novel Projects

Generate series with shared universes:

```
1. Generate Novel 1, save worldcast.json
2. Generate Novel 2, but reuse worldcast.json from Novel 1
3. Add new characters/locations to shared worldcast
4. Maintain continuity across novels
```

## Tips for Best Results

1. **Be Specific**: Detailed prompts yield better concepts
2. **Review Early**: Check concept and worldcast before continuing
3. **Iterate**: Don't be afraid to regenerate early stages
4. **Trust the Process**: The revision loop handles most issues
5. **Manual Touch-Ups**: Final manuscript may benefit from human editing

---

For more information, see the main [README.md](../README.md).
