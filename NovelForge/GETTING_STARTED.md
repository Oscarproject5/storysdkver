# Getting Started with NovelForge

This guide will help you generate your first novel using NovelForge in under 5 minutes.

## Prerequisites Check

Before starting, verify you have:

- [ ] Claude Code installed and running
- [ ] Python 3.8 or higher (`python --version`)
- [ ] This NovelForge directory

## Step 1: Install Dependencies (30 seconds)

```bash
cd NovelForge
pip install -r requirements.txt
```

This installs only PyYAML, which is needed for configuration files.

## Step 2: Choose Your Approach

### Option A: Fully Automated (Easiest) ⭐

Let Claude Code handle everything automatically:

**Simply ask Claude Code:**

```
"Generate a novel using the NovelForge system in this directory.
The novel should be about [your idea here]."
```

**Example:**
```
"Generate a novel using the NovelForge system in this directory.
The novel should be a sci-fi thriller about a memory thief who
discovers she's been stealing her own forgotten past."
```

Claude Code will:
1. Initialize the orchestrator
2. Invoke all 10 sub-agents in sequence
3. Handle revision loops automatically
4. Generate your complete manuscript

**Time**: 1-2 hours for a full 80,000-word novel

### Option B: Interactive Setup (Guided)

Run the quick-start script:

```bash
python quick_start.py
```

Follow the prompts to:
1. Enter your story idea
2. Generate workflow instructions
3. Let Claude Code execute them

### Option C: Manual Control (Learning)

For understanding each step, follow the detailed workflow guide:

```bash
# Read the guide
cat docs/WORKFLOW_GUIDE.md

# Or open in your editor
code docs/WORKFLOW_GUIDE.md
```

## Step 3: Monitor Progress

While NovelForge runs, you can monitor progress:

### Check Current Status

```bash
# View workflow state
cat artifacts/[job_id]/workflow_state.json

# See what stage you're at
cat artifacts/[job_id]/workflow_state.json | grep current_state
```

### View Generated Files

```bash
# List all artifacts
ls -R artifacts/[job_id]/

# Check draft scenes
ls artifacts/[job_id]/drafts/

# Review grade reports
ls artifacts/[job_id]/reports/*_grade.json
```

### Monitor Scene Quality

```bash
# View grades for all scenes
for file in artifacts/[job_id]/reports/*_grade.json; do
  echo "$file: $(cat $file | grep total_score)"
done
```

## Step 4: Review Output

When complete, your novel will be in:

```
artifacts/[job_id]/manuscript/
├── [TITLE]_manuscript.md      # Complete novel
├── [TITLE]_metadata.json      # Statistics
├── [TITLE]_story_bible.md     # Characters, locations, timeline
└── [TITLE]_package.zip        # Everything bundled
```

### Open Your Manuscript

```bash
# View in terminal
cat artifacts/[job_id]/manuscript/*_manuscript.md

# Or open in editor
code artifacts/[job_id]/manuscript/*_manuscript.md
```

### Check Statistics

```bash
# View metadata
cat artifacts/[job_id]/manuscript/*_metadata.json

# Pretty print
cat artifacts/[job_id]/manuscript/*_metadata.json | python -m json.tool
```

## Example: 5-Minute Novel Generation

Here's a complete example from start to finish:

### 1. Start Claude Code

```bash
# Make sure you're in the NovelForge directory
cd NovelForge
```

### 2. Ask Claude Code

```
Generate a novel using NovelForge about a detective in Victorian London
who investigates murders committed by someone who can manipulate shadows.
```

### 3. Wait for Completion

Claude Code will show you progress:

```
✓ Concept generated
✓ Story bible created (8 characters, 12 locations)
✓ Plot outlined (20 chapters, 68 beats)
✓ Scene cards generated (47 scenes)
✓ Drafting scenes... [1/47]
✓ Drafting scenes... [2/47]
...
✓ All scenes processed
✓ Manuscript packaged
✓ Complete!
```

### 4. Read Your Novel

```bash
# Find your novel
ls artifacts/novel_*/manuscript/

# Read it
cat artifacts/novel_*/manuscript/*_manuscript.md | less
```

## What You'll Get

After completion:

### Manuscript
- **Format**: Markdown (easily convertible to other formats)
- **Length**: 70,000-100,000 words
- **Structure**: 15-25 chapters, 40-60 scenes
- **Quality**: All scenes scored ≥78/100

### Story Bible
- **Characters**: Full bios with arcs
- **Locations**: Detailed setting descriptions
- **Timeline**: Day-by-day event sequence
- **World Rules**: Consistent magic/tech systems
- **Glossary**: Special terminology

### Metadata
- Word counts per chapter
- Quality scores per scene
- Revision history
- Timeline statistics

## Common Questions

### Q: How long does it take?

**A:** For a typical 80,000-word novel:
- Fast generation: 60-90 minutes
- High quality: 90-120 minutes
- The system processes ~40-60 scenes × ~1-2 minutes each

### Q: Can I customize the output?

**A:** Yes! Edit the configuration files:

```yaml
# configs/style.yaml - Change narrative style
narrative:
  pov: "first_person"    # or third_person_limited
  tense: "present"       # or past
  tone: "humorous"       # or dark, dramatic, etc.

# configs/rubric.yaml - Adjust quality standards
pass_threshold: 75  # Lower for faster, higher for better
```

### Q: What if I don't like the concept?

**A:** Just regenerate:

```
"Regenerate the concept for this novel. Make it more [specific request]."
```

Or manually edit `artifacts/[job_id]/concept.json` and continue from there.

### Q: Can I edit scenes during generation?

**A:** Yes! The system checks files, so you can:
1. Pause generation
2. Manually edit draft files in `artifacts/[job_id]/drafts/`
3. Continue generation

### Q: What if scenes keep failing?

**A:** Three options:
1. **Lower standards**: Edit `configs/rubric.yaml`, reduce `pass_threshold`
2. **Review issues**: Check `*_grade.json` reports for patterns
3. **Manual override**: Edit scenes directly and mark as approved

## Troubleshooting

### "Agent not found"

**Problem**: Sub-agent files missing

**Solution**:
```bash
# Verify all agents exist
ls .claude/agents/
# Should show: concept.md, worldcast.md, plotarchitect.md, etc.
```

### "Low scores across all scenes"

**Problem**: Rubric too strict

**Solution**:
```bash
# Edit rubric
nano configs/rubric.yaml
# Lower pass_threshold from 78 to 75 or 70
```

### "Continuity errors persist"

**Problem**: Story bible has contradictions

**Solution**:
```bash
# Review story bible
cat artifacts/[job_id]/worldcast.json
# Manually fix contradictions
# Regenerate affected scenes
```

### "Generation stopped midway"

**Problem**: Workflow interrupted

**Solution**:
```bash
# Check last state
cat artifacts/[job_id]/workflow_state.json

# Resume by asking Claude Code to continue from that state
"Continue the NovelForge generation from its last saved state"
```

## Next Steps

Once you've generated your first novel:

1. **Read the full README**: `README.md` for advanced features
2. **Explore customization**: Modify agents in `.claude/agents/`
3. **Review examples**: Check `docs/EXAMPLE_OUTPUT.md`
4. **Experiment**: Try different genres, styles, and settings

## Tips for Best Results

### ✅ Do:
- Be specific in your initial prompt
- Let the revision loop work (don't interrupt)
- Review early stages (concept, worldcast) before continuing
- Save successful configurations for future use

### ❌ Don't:
- Interrupt during scene processing
- Edit files while agents are reading them
- Set pass_threshold too high initially
- Delete intermediate files until complete

## Example Prompts That Work Well

### Genre Fiction
```
"A space opera about rival merchant families competing for
control of a wormhole network"
```

### Literary Fiction
```
"A contemplative novel about three generations of women running
a bookshop in a changing neighborhood"
```

### Mystery/Thriller
```
"A locked-room mystery on a luxury train traveling through
the Alps in winter"
```

### Fantasy
```
"A political fantasy where magic comes from bargains with
the seasons, and spring hasn't come in three years"
```

### Science Fiction
```
"First contact story where aliens communicate through
manipulating probability rather than language"
```

## Getting Help

1. **Check Documentation**:
   - `README.md` - Full guide
   - `docs/WORKFLOW_GUIDE.md` - Step-by-step
   - `docs/EXAMPLE_OUTPUT.md` - Sample outputs

2. **Review Configurations**:
   - `configs/style.yaml` - Narrative settings
   - `configs/rubric.yaml` - Quality standards

3. **Examine Agents**:
   - `.claude/agents/*.md` - Agent instructions

## Success Checklist

After your first run, verify:

- [ ] Manuscript file exists and is 70K+ words
- [ ] All chapters present (15-25 typically)
- [ ] Metadata shows completion stats
- [ ] Story bible included with characters/locations
- [ ] Package ZIP file created

If all checked, congratulations! You've successfully generated a novel with NovelForge! 🎉

---

**Ready to generate your first novel?**

```bash
# Option 1: Run quick start
python quick_start.py

# Option 2: Ask Claude Code directly
# "Generate a novel about [your idea]"
```

**Questions?** Check the [full README](README.md) or review [example outputs](docs/EXAMPLE_OUTPUT.md).
