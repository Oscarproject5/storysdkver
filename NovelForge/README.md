# NovelForge 🔨📚

**Automated Novel Generation using Claude Code Sub-Agents**

NovelForge is a modular workflow system that produces full-length novels (70,000-100,000 words) automatically while maintaining internal consistency across characters, locations, and timelines. It uses Claude Code's sub-agent system to break down the complex task of novel writing into specialized, focused agents.

## ✨ Features

- **Style Extraction**: Analyze and replicate the writing style of your favorite novels (Solo Leveling, Sanderson, etc.)
- **Modular Architecture**: 11 specialized sub-agents, each with a focused role
- **Consistency Enforcement**: Automated validators for POV, tense, timeline, and continuity
- **Quality Assurance**: Weighted rubric grading with automatic revision loops
- **State Management**: Persistent workflow state with artifact tracking
- **Deterministic & Reproducible**: JSON-based communication between agents
- **Extensible**: Easy to add new agents or modify existing workflows

## 📋 Table of Contents

- [Architecture](#architecture)
- [Sub-Agents](#sub-agents)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Workflow](#workflow)
- [Configuration](#configuration)
- [Extending NovelForge](#extending-novelforge)
- [Troubleshooting](#troubleshooting)

## 🏗️ Architecture

NovelForge uses a **state machine orchestrator** that coordinates specialized sub-agents:

```
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR                             │
│  (State Machine + Task Tool Coordination)                   │
└────────┬────────────────────────────────────────────────────┘
         │
         ├─► ConceptAgent ──────► concept.json
         │
         ├─► WorldCastAgent ────► worldcast.json
         │
         ├─► PlotArchitect ─────► plot.json
         │
         ├─► ScenePlanner ──────► scenes.json
         │
         ├─► DraftAgent ────────► scene_XXX_YYY_draft.md
         │
         ├─► ContinuityAgent ───► continuity_report.json
         │                            │
         │                            ▼
         ├─► LineEditor ────────► scene_XXX_YYY_edited.md
         │                            │
         │                            ▼
         ├─► SensitivityAgent ──► sensitivity_report.json
         │                            │
         │                            ▼
         ├─► RubricGrader ──────► grade_report.json
         │                            │
         │                            ▼ (if score < 78)
         │                      ┌─────────────┐
         │                      │ REVISION    │
         │                      │ LOOP        │
         │                      │ (max 3x)    │
         │                      └─────────────┘
         │                            │
         │                            ▼ (if score >= 78)
         └─► Packager ──────────► manuscript.md + metadata
```

## 🤖 Sub-Agents

### 0. StyleAnalyzerAgent (Optional)
**Purpose**: Extract writing style patterns from example text
**Input**: Example chapter/excerpt from any novel + optional user notes
**Output**: `style_extracted.json` (comprehensive style analysis with 47+ patterns)
**Use Case**: Replicate the style of Solo Leveling, Brandon Sanderson, or any author

📖 **[Learn more about Style Extraction](docs/STYLE_EXTRACTION_GUIDE.md)**

### 1. ConceptAgent
**Purpose**: Generate initial story concept
**Input**: User prompt (optional)
**Output**: `concept.json` (premise, genre, tone, themes, tagline)

### 2. WorldCastAgent
**Purpose**: Build comprehensive story bible
**Input**: Concept data
**Output**: `worldcast.json` (characters, locations, timeline, world rules, glossary)

### 3. PlotArchitect
**Purpose**: Create detailed plot outline
**Input**: Concept + WorldCast
**Output**: `plot.json` (acts, chapters, beats with estimated word counts)

### 4. ScenePlanner
**Purpose**: Convert beats into scene cards
**Input**: Plot + WorldCast
**Output**: `scenes.json` (detailed scene specifications with goal/conflict/outcome)

### 5. DraftAgent
**Purpose**: Write raw prose from scene cards
**Input**: Scene card + WorldCast + Style config
**Output**: `scene_XXX_YYY_draft.md` (800-3000 word scene)

### 6. ContinuityAgent
**Purpose**: Check for contradictions and consistency
**Input**: Draft + Scene card + WorldCast
**Output**: `continuity_report.json` (issues by type and severity)

### 7. LineEditor
**Purpose**: Polish prose for clarity and flow
**Input**: Draft + Continuity report
**Output**: `scene_XXX_YYY_edited.md` (polished prose)

### 8. SensitivityAgent
**Purpose**: Flag style violations and disallowed terms
**Input**: Edited scene + Style config
**Output**: `sensitivity_report.json` (style compliance issues)

### 9. RubricGrader
**Purpose**: Score scene against weighted rubric
**Input**: Edited scene + Reports + Rubric config
**Output**: `grade_report.json` (score 0-100, pass/fail, feedback)

**Rubric Criteria** (total 100 points):
- Clarity (15%): Prose comprehensibility
- Stakes (15%): Clear goals and consequences
- Pacing (15%): Scene rhythm and flow
- Continuity (20%): Internal consistency
- Voice (10%): POV and tone consistency
- Dialogue (10%): Natural, distinct character voices
- Description (10%): Vivid without purple prose
- Grammar (5%): Technical correctness

**Pass Threshold**: 78/100

### 10. Packager
**Purpose**: Compile final manuscript
**Input**: All approved scenes + Concept + WorldCast
**Output**: Complete manuscript bundle (Markdown + JSON + ZIP)

## 📦 Installation

### Prerequisites

- **Claude Code**: [Install Claude Code](https://docs.claude.com/en/docs/claude-code/installation)
- **Python 3.8+**: For orchestrator and validators
- **PyYAML**: `pip install pyyaml`

### Setup

```bash
# Clone or download NovelForge
cd NovelForge

# Install Python dependencies
pip install pyyaml

# Verify structure
ls -R .claude/agents/  # Should show all agent .md files
```

### Directory Structure

```
NovelForge/
├── .claude/
│   ├── agents/              # Sub-agent configurations
│   │   ├── concept.md
│   │   ├── worldcast.md
│   │   ├── plotarchitect.md
│   │   ├── sceneplanner.md
│   │   ├── draft.md
│   │   ├── continuity.md
│   │   ├── lineeditor.md
│   │   ├── sensitivity.md
│   │   ├── grader.md
│   │   └── packager.md
│   └── commands/            # Slash commands
│       ├── generate-novel.md
│       ├── continue-novel.md
│       └── review-novel.md
├── configs/
│   ├── style.yaml          # Narrative constraints
│   └── rubric.yaml         # Grading criteria
├── orchestrator/
│   └── orchestrator.py     # State machine
├── validators/
│   └── validators.py       # Automated checks
├── schemas/
│   └── schemas.py          # Data structures
├── docs/
│   ├── WORKFLOW_GUIDE.md
│   ├── EXAMPLE_OUTPUT.md
│   └── ...
├── artifacts/              # Generated files (created on run)
├── bible/                  # Story bible storage
├── run_novelforge.py       # Demo runner
├── quick_start.py          # Interactive setup
└── README.md
```

## 🚀 Quick Start

### Option 1: Slash Command (Easiest) ⭐

NovelForge includes Claude Code slash commands for easy invocation:

```bash
# Generate a new novel
/generate-novel

# Resume an interrupted generation
/continue-novel

# Review a completed novel's quality
/review-novel
```

Simply type `/generate-novel` in Claude Code and describe your novel idea when prompted!

### Option 2: Direct Prompt (Also Easy)

Ask Claude Code directly:

```
"Use the NovelForge system to generate a novel about [your idea].
Start with the orchestrator to coordinate the sub-agents."
```

Claude Code will:
1. Initialize the orchestrator
2. Invoke each sub-agent in sequence using the Task tool
3. Handle revision loops automatically
4. Generate the final manuscript

### Option 3: Manual Execution (For Understanding Workflow)

```bash
# Run demonstration
python run_novelforge.py

# See revision loop example
python run_novelforge.py --revision
```

### Option 4: Step-by-Step (Educational)

```python
from orchestrator.orchestrator import NovelForgeOrchestrator

# Initialize
orch = NovelForgeOrchestrator(job_id="my_novel_001")

# Stage 1: Concept
task = orch.run_concept_stage(user_prompt="A detective in Victorian London")
print(task['prompt'])  # Pass this to Claude Code Task tool

# Continue through stages...
```

## 🎯 Slash Commands

NovelForge includes three convenient slash commands for Claude Code:

### `/generate-novel`
**Purpose**: Generate a complete novel from scratch

**Usage**:
```
/generate-novel
```

Then choose your writing style and describe your novel idea when prompted. The command will:
- **Ask about style**: Use default or extract from example (e.g., Solo Leveling chapter)
- Ask for your novel requirements
- Initialize the orchestrator
- Run through all stages automatically
- Generate complete manuscript matching your chosen style

**Time**: ~1-2 hours for 80,000-word novel
**Style extraction**: +30-90 seconds if using example text

### `/continue-novel`
**Purpose**: Resume an interrupted generation

**Usage**:
```
/continue-novel
```

The command will:
- Find your most recent incomplete novel
- Determine where to resume
- Continue from that point
- Complete the manuscript

**Use when**: Generation was interrupted, computer crashed, or you need to pause

### `/review-novel`
**Purpose**: Analyze quality and statistics of completed novel

**Usage**:
```
/review-novel
```

The command will:
- Find your most recent completed novel
- Calculate comprehensive statistics
- Analyze quality trends
- Provide detailed report with scores, metrics, and recommendations

**Output**: Quality report with average scores, revision rates, common issues, and excerpts

## 🔄 Workflow

### Complete Pipeline

```
0. STYLE_EXTRACTION (Optional)
   Input: Example text from favorite novel
   Output: style_extracted.json
   ↓
1. CONCEPT
   Input: User prompt
   Output: concept.json
   ↓
2. WORLD_CAST
   Input: concept.json
   Output: worldcast.json (characters, locations, timeline, glossary)
   ↓
3. PLOT
   Input: concept.json + worldcast.json
   Output: plot.json (acts, beats, chapters)
   ↓
4. SCENES
   Input: plot.json + worldcast.json
   Output: scenes.json (scene cards with goal/conflict/outcome)
   ↓
5. FOR EACH SCENE:
   ↓
   5a. DRAFT
       Input: scene_card + worldcast + style
       Output: scene_XXX_YYY_draft.md
       ↓
   5b. CONTINUITY
       Input: draft + scene_card + worldcast
       Output: continuity_report.json
       ↓
   5c. EDIT
       Input: draft + continuity_report
       Output: scene_XXX_YYY_edited.md
       ↓
   5d. SENSITIVITY
       Input: edited scene + style
       Output: sensitivity_report.json
       ↓
   5e. GRADE
       Input: edited scene + reports + rubric
       Output: grade_report.json
       ↓
   5f. IF score < 78 AND revisions < 3:
       ← LOOP back to CONTINUITY
       ELSE: Continue to next scene
   ↓
6. PACKAGE
   Input: All approved scenes + concept + worldcast
   Output: Complete manuscript bundle
   ↓
7. COMPLETE ✓
```

### Revision Loop Detail

When a scene scores below the threshold (default 78/100):

```python
scene_id = "scene_003_002"
grade_report = {"total_score": 72, "passed": False}

if orchestrator.should_revise_scene(scene_id, grade_report):
    # Increment revision counter
    orchestrator.increment_revision_count(scene_id)  # Now at 1/3

    # Re-run improvement pipeline
    # 1. CONTINUITY: Re-check with updated context
    # 2. EDIT: Apply fixes from continuity issues
    # 3. SENSITIVITY: Verify style compliance
    # 4. GRADE: Score again

    # If still < 78 and revisions < 3: Loop again
    # If score >= 78 or revisions == 3: Accept and continue
```

## ⚙️ Configuration

### `configs/style.yaml`

Define narrative constraints:

```yaml
narrative:
  pov: "third_person_limited"  # first_person, third_person_omniscient
  tense: "past"                 # present
  tone: "dramatic"              # dark, humorous, satirical, etc.
  voice: "neutral"              # formal, casual, poetic

constraints:
  disallowed_words:
    - "suddenly"
    - "very"
    - "really"

  max_pov_switches_per_scene: 0
  enforce_tense_consistency: true
  max_adjectives_per_sentence: 3

quality:
  min_scene_length: 800
  max_scene_length: 3000
  target_length: 80000        # Total novel word count
```

### `configs/rubric.yaml`

Define grading weights and thresholds:

```yaml
weights:
  clarity: 15
  stakes: 15
  pacing: 15
  continuity: 20
  voice: 10
  dialogue: 10
  description: 10
  grammar: 5

pass_threshold: 78
max_revision_loops: 3
```

## 🔧 Extending NovelForge

### Adding a New Agent

1. **Create agent configuration** in `.claude/agents/newagent.md`:

```markdown
---
name: newagent-agent
description: What this agent does
tools: Read, Write
model: sonnet
---

You are NewAgent, a specialist for [purpose].

# Your Role
[Define role and responsibilities]

# Input Format
[Specify inputs]

# Output Format
[Specify outputs with JSON schema]

# Quality Standards
[Define quality criteria]

# Critical Rules
[List rules]
```

2. **Add to orchestrator** in `orchestrator/orchestrator.py`:

```python
def run_newagent_stage(self, inputs: dict) -> Dict[str, Any]:
    self._transition_to(State.NEWAGENT)

    task_prompt = self.get_task_prompt("newagent", inputs)

    return {
        "agent": "newagent-agent",
        "description": "Run new agent",
        "prompt": task_prompt,
        "output_file": f"{self.artifacts_dir}/newagent_output.json"
    }
```

3. **Add to State enum**:

```python
class State(Enum):
    # ...
    NEWAGENT = "newagent"
```

### Customizing Validators

Edit `validators/validators.py` to modify validation logic:

```python
class CustomValidator:
    def validate(self, content: str) -> ValidationReport:
        issues = []

        # Your custom validation logic
        if some_condition:
            issues.append(ValidationIssue(
                type="CUSTOM",
                severity="major",
                location="...",
                evidence="...",
                fix_suggestion="..."
            ))

        return ValidationReport(ok=len(issues)==0, issues=issues)
```

### Adjusting Workflow

Modify `orchestrator.py` to change the workflow sequence or add conditional branches:

```python
def run_custom_workflow(self, job_id: str):
    # Custom workflow logic
    if condition:
        self.run_alternate_path()
    else:
        self.run_standard_path()
```

## 📊 Output Files

After completion, you'll find:

```
artifacts/[job_id]/
├── concept.json                    # Story concept
├── worldcast.json                  # Complete story bible
├── plot.json                       # Plot structure
├── scenes.json                     # Scene cards
├── drafts/
│   ├── scene_001_001_draft.md
│   ├── scene_001_001_edited.md
│   └── ... (all scenes)
├── reports/
│   ├── scene_001_001_continuity.json
│   ├── scene_001_001_sensitivity.json
│   ├── scene_001_001_grade.json
│   └── ... (all reports)
├── manuscript/
│   ├── [TITLE]_manuscript.md      # Complete novel
│   ├── [TITLE]_metadata.json      # Statistics
│   ├── [TITLE]_story_bible.md     # Reference
│   └── [TITLE]_package.zip        # Complete bundle
└── workflow_state.json             # State tracking
```

## 🐛 Troubleshooting

### "Agent not found" error

**Cause**: Sub-agent configuration file missing or misnamed

**Solution**: Verify all files exist in `.claude/agents/` with exact names:
```bash
ls .claude/agents/
# Should show: concept.md, worldcast.md, plotarchitect.md, etc.
```

### Scene stuck in revision loop

**Cause**: Scene repeatedly fails grading but revision limit not reached

**Solution**: Check grade reports for specific issues:
```bash
cat artifacts/[job_id]/reports/scene_XXX_YYY_grade.json
```

Look for patterns in feedback and adjust style config or validators.

### Continuity errors persist

**Cause**: Story bible inconsistencies or validator configuration

**Solution**:
1. Review `worldcast.json` for contradictions
2. Check validator settings in `style.yaml`
3. Manually review `continuity_report.json` for false positives

### Low grades across all scenes

**Cause**: Rubric weights don't match content quality

**Solution**: Adjust `rubric.yaml`:
- Lower `pass_threshold` (e.g., 75 instead of 78)
- Redistribute weights to emphasize different criteria
- Review grading feedback for patterns

## 📝 Example Usage

### Generate a Novel

```python
from orchestrator.orchestrator import NovelForgeOrchestrator

# Initialize
orch = NovelForgeOrchestrator(job_id="scifi_novel_001")

# Generate concept
concept_task = orch.run_concept_stage(
    user_prompt="A memory thief discovers dark secrets about her own past"
)

# In Claude Code, you would now use Task tool:
# Task(description="Generate concept", prompt=concept_task['prompt'], ...)

# Continue through workflow...
```

### Check Workflow State

```python
import json

with open("artifacts/my_novel_001/workflow_state.json", 'r') as f:
    state = json.load(f)
    print(f"Current state: {state['current_state']}")
    print(f"Scenes completed: {len(state['grade_reports'])}")
```

### Resume Interrupted Workflow

```python
# Load existing state
orch = NovelForgeOrchestrator(job_id="my_novel_001")
orch._load_state()

# Continue from current state
if orch.state.current_state == State.DRAFT:
    # Resume drafting scenes
    pass
```

## 🤝 Contributing

NovelForge is designed to be extensible. To contribute:

1. Create new agents for specific tasks (e.g., DialoguePolisher, PlotHoleDetector)
2. Enhance validators with more sophisticated checks
3. Add new output formats (epub, PDF, etc.)
4. Improve grading rubrics with domain-specific criteria

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

Built using [Claude Code](https://claude.com/claude-code) sub-agent system.

---

**Happy Novel Writing! 📚✨**

For issues or questions, consult the troubleshooting section or review the agent configuration files in `.claude/agents/`.
