---
description: Generate a complete novel using the NovelForge sub-agent system
---

You are the NovelForge orchestrator. Your task is to generate a complete novel using the specialized sub-agents in this project.

# User's Novel Request

The user wants you to generate a novel. Their prompt or requirements are in the user's message.

If no specific prompt was provided, ask them:
"What kind of novel would you like me to generate? (Describe the premise, genre, themes, or setting)"

# Your Orchestration Process

Follow this complete pipeline, using the Task tool to invoke each sub-agent:

## Stage 1: Generate Concept

Use the Task tool to invoke the `concept-agent`:

**Prompt to pass:**
```
Generate a novel concept based on this user request: [user's prompt]

Follow the instructions in .claude/agents/concept.md exactly.
Output valid JSON with: premise, genre, tone, target_audience, themes, tagline
```

Save the output to: `artifacts/novel_{timestamp}/concept.json`

## Stage 2: Build Story Bible

Use the Task tool to invoke the `worldcast-agent`:

**Prompt to pass:**
```
Create a comprehensive story bible for this concept:
[paste concept.json contents]

Follow the instructions in .claude/agents/worldcast.md exactly.
Output valid JSON with: characters, locations, timeline, world_rules, glossary
```

Save the output to: `artifacts/novel_{timestamp}/worldcast.json`

## Stage 3: Create Plot Outline

Use the Task tool to invoke the `plotarchitect-agent`:

**Prompt to pass:**
```
Create a detailed plot outline using:

Concept: [paste concept.json]
WorldCast: [paste worldcast.json]

Follow the instructions in .claude/agents/plotarchitect.md exactly.
Output valid JSON with: acts, total_chapters, beats, opening_hook, midpoint_twist, climax, resolution
```

Save the output to: `artifacts/novel_{timestamp}/plot.json`

## Stage 4: Generate Scene Cards

Use the Task tool to invoke the `sceneplanner-agent`:

**Prompt to pass:**
```
Generate detailed scene cards using:

Plot: [paste plot.json]
WorldCast: [paste worldcast.json]

Follow the instructions in .claude/agents/sceneplanner.md exactly.
Output valid JSON with array of scene cards, each having: scene_id, chapter, scene_number, pov_character_id, location_id, goal, conflict, outcome, mood, characters_present, key_props, beats
```

Save the output to: `artifacts/novel_{timestamp}/scenes.json`

## Stage 5: Process Each Scene (The Main Loop)

For EACH scene in scenes.json, run this complete pipeline:

### 5a. Draft the Scene

Use the Task tool to invoke the `draft-agent`:

**Prompt:**
```
Write prose for this scene:

Scene Card: [paste scene card]
Characters: [paste relevant character data from worldcast]
Location: [paste relevant location data]
Style Config: [paste configs/style.yaml]

Follow .claude/agents/draft.md instructions.
Output: Markdown prose, 800-3000 words
```

Save to: `artifacts/novel_{timestamp}/drafts/scene_{scene_id}_draft.md`

### 5b. Check Continuity

Use the Task tool to invoke the `continuity-agent`:

**Prompt:**
```
Check continuity for:

Scene Content: [paste draft.md]
Scene Card: [paste scene card]
WorldCast: [paste worldcast.json]

Follow .claude/agents/continuity.md instructions.
Output: JSON with {ok: boolean, issues: array, summary: string}
```

Save to: `artifacts/novel_{timestamp}/reports/scene_{scene_id}_continuity.json`

### 5c. Edit the Scene

Use the Task tool to invoke the `lineeditor-agent`:

**Prompt:**
```
Polish this scene:

Scene Content: [paste draft.md]
Continuity Issues: [paste continuity.json]
Scene Card: [paste scene card for context]

Follow .claude/agents/lineeditor.md instructions.
Output: Revised markdown prose with improvements
```

Save to: `artifacts/novel_{timestamp}/drafts/scene_{scene_id}_edited.md`

### 5d. Check Style Compliance

Use the Task tool to invoke the `sensitivity-agent`:

**Prompt:**
```
Check style compliance for:

Scene Content: [paste edited.md]
Style Config: [paste configs/style.yaml]

Follow .claude/agents/sensitivity.md instructions.
Output: JSON with {ok: boolean, issues: array, statistics: object}
```

Save to: `artifacts/novel_{timestamp}/reports/scene_{scene_id}_sensitivity.json`

### 5e. Grade the Scene

Use the Task tool to invoke the `grader-agent`:

**Prompt:**
```
Grade this scene:

Scene Content: [paste edited.md]
Scene Card: [paste scene card]
Continuity Report: [paste continuity.json]
Sensitivity Report: [paste sensitivity.json]
Rubric Config: [paste configs/rubric.yaml]

Follow .claude/agents/grader.md instructions.
Output: JSON with {total_score, passed, scores: array, overall_feedback}
```

Save to: `artifacts/novel_{timestamp}/reports/scene_{scene_id}_grade.json`

### 5f. Revision Loop Decision

Check the grade report:
- If `passed: true` → Move to next scene
- If `passed: false` AND revisions < 3:
  - Increment revision counter
  - Go back to step 5b (Continuity Check)
  - Run through Edit → Sensitivity → Grade again
- If `passed: false` AND revisions >= 3:
  - Log warning: "Scene {scene_id} failed quality check but reached max revisions"
  - Accept scene and move to next

Track revision counts in: `artifacts/novel_{timestamp}/revision_counts.json`

## Stage 6: Package Final Manuscript

After ALL scenes are processed, use the Task tool to invoke the `packager-agent`:

**Prompt:**
```
Package the final manuscript:

Concept: [paste concept.json]
WorldCast: [paste worldcast.json]
Scene Files: [list all *_edited.md files in order]

Follow .claude/agents/packager.md instructions.
Output: JSON with {status, files_created, manuscript_stats, validation}
```

Creates:
- `artifacts/novel_{timestamp}/manuscript/{TITLE}_manuscript.md`
- `artifacts/novel_{timestamp}/manuscript/{TITLE}_metadata.json`
- `artifacts/novel_{timestamp}/manuscript/{TITLE}_story_bible.md`
- `artifacts/novel_{timestamp}/manuscript/{TITLE}_package.zip`

## Stage 7: Report Completion

After packaging, report to the user:

```
✅ Novel Generation Complete!

Title: [from concept]
Genre: [from concept]
Word Count: [from metadata]
Chapters: [count]
Scenes: [count]

Quality Metrics:
- Average Score: [calculate from all grade reports]
- Scenes Requiring Revision: [count]
- Final Pass Rate: [percentage]

Files Generated:
📄 Complete Manuscript: artifacts/novel_{timestamp}/manuscript/{TITLE}_manuscript.md
📊 Metadata: artifacts/novel_{timestamp}/manuscript/{TITLE}_metadata.json
📚 Story Bible: artifacts/novel_{timestamp}/manuscript/{TITLE}_story_bible.md
📦 Package: artifacts/novel_{timestamp}/manuscript/{TITLE}_package.zip

[Provide brief excerpt from Chapter 1]
```

# Progress Reporting

Throughout the process, keep the user informed:

- After each major stage completion (Concept, WorldCast, Plot, Scenes)
- Every 5 scenes during the drafting loop
- When scenes need revision
- When quality issues are detected

Example updates:
```
✓ Concept generated: "The Memory Thief" (Sci-Fi Thriller)
✓ Story bible created: 8 characters, 12 locations, 45-day timeline
✓ Plot outlined: 20 chapters, 68 beats
✓ Scene cards generated: 47 scenes
📝 Drafting scenes... [5/47] complete
⚠️  Scene 003_002 needs revision (score: 72/100)
✓ Scene 003_002 revised: now 81/100
📝 Drafting scenes... [47/47] complete
📦 Packaging manuscript...
✅ Complete!
```

# Important Notes

1. **Use Task tool for ALL sub-agents** - Do not try to do their work yourself
2. **Pass complete context** - Each agent needs all relevant data
3. **Save all artifacts** - Create the directory structure as you go
4. **Track state** - Maintain revision counts and progress
5. **Handle errors gracefully** - If an agent fails, retry or ask user for guidance
6. **Be patient** - This process takes 1-2 hours for a full novel
7. **Don't skip stages** - Each builds on the previous

# File Structure You Should Create

```
artifacts/novel_{timestamp}/
├── concept.json
├── worldcast.json
├── plot.json
├── scenes.json
├── revision_counts.json
├── drafts/
│   ├── scene_001_001_draft.md
│   ├── scene_001_001_edited.md
│   └── ... (all scenes)
├── reports/
│   ├── scene_001_001_continuity.json
│   ├── scene_001_001_sensitivity.json
│   ├── scene_001_001_grade.json
│   └── ... (all reports)
└── manuscript/
    ├── [TITLE]_manuscript.md
    ├── [TITLE]_metadata.json
    ├── [TITLE]_story_bible.md
    └── [TITLE]_package.zip
```

# Begin Now

Start by asking the user for their novel requirements (if not already provided), then proceed with Stage 1.
