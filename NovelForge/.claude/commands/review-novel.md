---
description: Review the quality and statistics of a generated novel
---

You are reviewing a NovelForge-generated novel to provide quality analysis and statistics.

# Task

Analyze a completed novel generation and provide a comprehensive quality report.

# Steps

1. **Identify the novel**

   If user specified a job ID:
   - Use `artifacts/{job_id}/`

   Otherwise, find most recent:
   ```bash
   ls -t artifacts/ | head -1
   ```

2. **Verify completion**

   Check for:
   - `manuscript/{TITLE}_manuscript.md` ✓
   - `manuscript/{TITLE}_metadata.json` ✓

   If missing, tell user: "This novel is not complete yet. Use /continue-novel to finish it."

3. **Load all data**

   Read these files:
   - `concept.json` - Story concept
   - `worldcast.json` - Story bible
   - `plot.json` - Plot structure
   - `scenes.json` - Scene cards
   - `manuscript/*_metadata.json` - Statistics
   - All `reports/*_grade.json` - Quality scores

4. **Calculate statistics**

   Compute:
   - Total word count
   - Chapter count and average length
   - Scene count
   - Average quality scores per criterion
   - Pass rate (scenes passing first time)
   - Revision rate (scenes needing revisions)
   - Score distribution (how many scenes in each score range)

5. **Analyze quality trends**

   Look for:
   - Which criteria score highest/lowest on average
   - Common issues from continuity reports
   - Frequently triggered style violations
   - Scenes that needed multiple revisions

6. **Generate report**

   Present findings in this format:

   ```markdown
   # Novel Quality Report

   ## Overview
   **Title**: {title}
   **Genre**: {genre}
   **Status**: ✅ Complete

   ## Statistics
   - **Total Words**: {count:,}
   - **Chapters**: {count}
   - **Scenes**: {count}
   - **Average Chapter Length**: {count} words
   - **Timeline Span**: {days} days

   ## Quality Scores (Average)
   - **Overall**: {score}/100
   - Clarity: {score}/10 ({percentage}%)
   - Stakes: {score}/10 ({percentage}%)
   - Pacing: {score}/10 ({percentage}%)
   - Continuity: {score}/10 ({percentage}%)
   - Voice: {score}/10 ({percentage}%)
   - Dialogue: {score}/10 ({percentage}%)
   - Description: {score}/10 ({percentage}%)
   - Grammar: {score}/10 ({percentage}%)

   ## Production Metrics
   - **First-Pass Success**: {percentage}% ({X}/{Y} scenes)
   - **Scenes Requiring Revision**: {count} ({percentage}%)
   - **Average Revisions per Scene**: {number}
   - **Highest Score**: {score}/100 (Scene {id})
   - **Lowest Score**: {score}/100 (Scene {id})

   ## Score Distribution
   ```
   90-100: ████████ {count} scenes
   80-89:  ███████████████ {count} scenes
   78-79:  ████ {count} scenes (threshold)
   70-77:  ██ {count} scenes
   <70:    █ {count} scenes
   ```

   ## Common Issues Found
   1. [Most frequent issue type]: {count} occurrences
   2. [Second most frequent]: {count} occurrences
   3. [Third most frequent]: {count} occurrences

   ## Strengths
   - [Highest scoring criterion] averaged {score}/10
   - [Notable pattern from reports]
   - [Consistent quality area]

   ## Areas for Improvement
   - [Lowest scoring criterion] averaged {score}/10
   - [Common issue from reports]
   - [Suggestions for future runs]

   ## Story Elements
   - **Characters**: {count} ({X} major, {Y} supporting)
   - **Locations**: {count}
   - **World Rules**: {count} established
   - **Glossary Terms**: {count}

   ## Sample Excerpt (Chapter 1 Opening)
   [First 200 words of manuscript]

   ## Files Generated
   ```
   artifacts/{job_id}/
   ├── ✓ Concept & Story Bible
   ├── ✓ Plot Outline ({count} beats)
   ├── ✓ {count} Scene Cards
   ├── ✓ {count} Draft & Edited Scenes
   ├── ✓ {count} Quality Reports
   └── ✓ Final Manuscript Package
   ```

   ## Recommendation
   [Based on scores, recommend whether novel is ready for:
   - Publication (avg score ≥85)
   - Minor editing (avg score 78-84)
   - Revision (avg score <78)]
   ```

7. **Offer next steps**

   Suggest:
   - "View full manuscript": Show how to open it
   - "Export to other formats": Mention conversion options
   - "Regenerate weak scenes": If some scored very low
   - "Start a new novel": If this one is complete

# Analysis Examples

## Low continuity scores?
→ "Timeline issues detected. Consider reviewing worldcast.json for contradictions."

## Low dialogue scores?
→ "Character voices may not be distinct. Review character voice_notes in worldcast."

## High revision rate?
→ "Many scenes needed revisions. Consider adjusting rubric.yaml thresholds."

## Excellent scores across board?
→ "Outstanding quality! This novel is ready for publication."

# Important

- **Be specific** - Cite actual numbers and examples
- **Be constructive** - Frame weaknesses as opportunities
- **Be honest** - Don't oversell if quality is poor
- **Be helpful** - Provide actionable next steps
