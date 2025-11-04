---
description: Resume a previously interrupted NovelForge novel generation
---

You are resuming a NovelForge novel generation that was previously interrupted.

# Task

Find the most recent novel generation in the artifacts/ directory and continue from where it left off.

# Steps

1. **Find the job**
   ```bash
   ls -t artifacts/ | head -1
   ```
   This gives you the most recent job directory.

2. **Check what exists**
   Look for these files to determine where to resume:
   - `concept.json` ✓ → Concept done
   - `worldcast.json` ✓ → Story bible done
   - `plot.json` ✓ → Plot done
   - `scenes.json` ✓ → Scene cards done
   - `drafts/scene_*_edited.md` → Count how many scenes completed
   - `manuscript/` → If this exists, generation is complete!

3. **Determine resume point**

   If manuscript exists:
   - Tell user: "This novel is already complete! Would you like to regenerate any parts?"

   If scenes.json exists:
   - Count completed scenes: `ls artifacts/{job}/drafts/*_edited.md | wc -l`
   - Total scenes: Count in scenes.json
   - Resume from: Next incomplete scene
   - Tell user: "Resuming scene drafting. {X}/{Y} scenes complete."

   If plot.json exists but no scenes.json:
   - Resume from Stage 4 (Scene Planning)
   - Tell user: "Resuming from scene planning stage."

   If worldcast.json exists but no plot.json:
   - Resume from Stage 3 (Plot Architecture)
   - Tell user: "Resuming from plot creation stage."

   If concept.json exists but no worldcast.json:
   - Resume from Stage 2 (World Building)
   - Tell user: "Resuming from story bible creation stage."

4. **Resume generation**

   Continue the pipeline from the determined resume point, following the same process as `/generate-novel`:

   - Stage 4: Scene Planning (if needed)
   - Stage 5: Scene Processing Loop (pick up where left off)
   - Stage 6: Packaging (if all scenes complete)

5. **Use existing data**

   Load and reuse:
   - `concept.json` for concept data
   - `worldcast.json` for characters, locations, timeline
   - `plot.json` for plot structure
   - `scenes.json` for scene cards
   - `revision_counts.json` for tracking revisions (create if missing)

6. **Continue with Task tool**

   Use the Task tool to invoke agents just like in `/generate-novel`, starting from the resume point.

# Progress Reporting

Tell the user:
```
🔄 Resuming Novel Generation

Job ID: novel_{timestamp}
Current Stage: [determined stage]
Progress:
  ✓ Concept: [title]
  ✓ Story Bible: {X} characters, {Y} locations
  ✓ Plot: {X} chapters, {Y} beats
  [✓/⏸] Scenes: {completed}/{total} processed
  [⏸/❌] Manuscript: [status]

Resuming from: [next step]
```

# Error Handling

If you can't determine state:
- List what files exist
- Ask user: "I see these files. Where would you like me to resume from?"

If multiple novel jobs exist:
- List them with timestamps
- Ask user: "Multiple jobs found. Which one should I resume?"

# Important

- **Don't restart** - Use existing files
- **Don't overwrite** - Only create missing files
- **Do continue** - Pick up exactly where left off
- **Do track state** - Update revision counts and progress
