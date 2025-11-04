# NovelForge Style Extraction Guide

## Overview

NovelForge now supports **style extraction** - the ability to analyze an example chapter or excerpt from any novel and replicate its writing style throughout your generated novel.

Instead of using the default style configuration, you can provide a sample of writing you love (like Solo Leveling, Brandon Sanderson, Agatha Christie, etc.) and NovelForge will:

1. Analyze the example text across 10+ dimensions
2. Extract specific patterns (sentence structure, dialogue style, pacing, etc.)
3. Generate your novel matching those patterns

## When to Use Style Extraction

**Use style extraction when:**
- You want your novel to "feel like" a specific published work
- You have a particular narrative voice in mind
- You're targeting a specific genre with distinct conventions (LitRPG, cozy mystery, etc.)
- You want consistent stylistic elements throughout your novel

**Use default style when:**
- You want a clean, professional narrative without specific constraints
- You're experimenting with story ideas and style isn't critical yet
- You don't have a reference example in mind

## How to Use Style Extraction

### Step 1: Prepare Your Example Text

**Requirements:**
- **Length**: 1,000-15,000 words recommended
  - Too short (<500 words): May miss important patterns
  - Too long (>20,000 words): Analysis takes longer, may include inconsistencies
- **Quality**: Should be representative of the style you want
  - First chapter of a novel is ideal
  - Complete scenes work better than fragments
- **Format**: Plain text or Markdown (.txt, .md)

**Example sources:**
- First chapter of a published novel
- Sample chapters from web novels
- Fan translations (if you're writing in that style)
- Your own previous writing

### Step 2: Run Style Extraction

#### Option A: Using the /generate-novel command (Recommended)

```
/generate-novel
```

When prompted about style, choose option 2:

```
2. Extract style from example - Provide a chapter or excerpt from a novel you love
```

Then either:
- **Paste the text directly** into the conversation
- **Provide a file path**: `C:\Users\YourName\Documents\solo_leveling_ch1.txt`

Optional: Add notes about what you like:
```
"I love the urgent pacing, short punchy sentences during action,
and the LitRPG system message formatting"
```

#### Option B: Using the Python orchestrator directly

```python
from orchestrator.orchestrator import NovelForgeOrchestrator

# Create orchestrator
job_id = "novel_20251011_150000"
orchestrator = NovelForgeOrchestrator(job_id=job_id, use_extracted_style=True)

# Run style extraction
task = orchestrator.run_style_extraction_stage(
    example_text="path/to/example_chapter.txt",
    user_notes="Love the rapid dialogue and cinematic action"
)

# Execute the task (in Claude Code, use Task tool with task['prompt'])
# Save output to task['output_file']
```

### Step 3: Review Extracted Style

After extraction, check the generated `style_extracted.json` file:

```json
{
  "style_metadata": {
    "source_title": "Solo Leveling Chapter 1",
    "analyzed_word_count": 2847,
    "genre": "LitRPG, Action Fantasy",
    "confidence_level": "high"
  },
  "sentence_patterns": {
    "length_distribution": {
      "ultra_short_1_5_words": 15,
      "short_6_15_words": 35,
      "medium_16_25_words": 30
    }
  },
  "dialogue_style": {
    "exchange_style": "rapid_fire_single_lines",
    "profanity": {
      "level": "moderate",
      "censorship_style": "asterisk_middle_letter"
    }
  }
  // ... many more patterns
}
```

### Step 4: Generate Your Novel

The style will automatically be applied to all stages:
- Concept generation
- Plot structure
- Scene drafting
- Line editing
- Style compliance checking

## Example: Solo Leveling Style

### Input Example Text

```markdown
Part 0: Prologue

[Daily Quest is now available.]

An articulate voice of a young female.

This was definitely not a game. Of course, it wasn't a dream, either.

But, her voice definitely resounded within my head. Hell, I could even
see the quest window floating in mid-air, too.

'Could it be… Even today?"

While fervently praying in my head, I cautiously opened the information window.

Ttiring….

[Daily Quest: Preparations to become strong]

Press-up, 100 times: Incomplete (0/100)
Sit-up, 100 times: Incomplete (0/100)
Squat, 100 times: Incomplete (0/100)
Running, 10 km: Incomplete (0/10)

※Warning: Incompletion of Daily Quests will result in appropriate
levels of punishment.
```

### Extracted Style Patterns

The analyzer would detect:

**Narrative Structure:**
- POV: Third person limited
- Tense: Past tense
- Voice: Casual, accessible, urgent

**Sentence Patterns:**
- 15% ultra-short (1-5 words): "This was definitely not a game."
- Frequent sentence fragments for emphasis
- Staccato rhythm during action

**Formatting:**
- System messages in brackets: `[Daily Quest is now available.]`
- Sound effects in caps: "THUD!!" "Ttiring…."
- Chapter structure: "Part X: Title"
- Internal thoughts with single quotes: `'Could it be…'`

**Dialogue Style:**
- Rapid-fire single-line exchanges
- Moderate profanity, censored with asterisks
- Natural speech with fragments

**Pacing:**
- In medias res openings
- Constant tension
- 2-3 false victories per chapter
- Cliffhanger endings

### Output Using This Style

When you generate a novel with this extracted style, your scenes will match:

```markdown
Part 3: The Awakening

[New Skill Acquired: Shadow Step]

Elena's eyes widened.

'No way.'

The notification hung in her vision, translucent and impossibly real.
She'd seen dozens of Hunters with system interfaces, but she'd never—

THUD.

The warehouse door slammed open behind her.

"There!" Marcus's voice echoed through the empty space. "Don't let her escape!"

Elena didn't think.

[Shadow Step - Activated]

The world blurred.

One moment she was standing by the crates. The next, she was across
the room, heart pounding, staring at the space where she'd just been.

'It worked. It actually worked.'

※Warning: Skill cooldown - 30 seconds remaining
```

Notice how it matches:
- System messages in brackets
- Ultra-short sentences: "Elena didn't think."
- Sound effects: "THUD."
- Internal thoughts with single quotes
- Part-based chapter structure
- Present action with urgent pacing

## Advanced: Combining Styles

You can provide multiple examples and ask the analyzer to focus on specific aspects:

```
"Here are two examples:

EXAMPLE 1 (Solo Leveling Chapter 1):
[paste text]

EXAMPLE 2 (The Name of the Wind excerpt):
[paste text]

Please extract:
- Sentence pacing and action style from Solo Leveling
- Descriptive prose quality from Name of the Wind
- Dialogue style from Solo Leveling
"
```

The analyzer will prioritize patterns from the specified sources.

## Troubleshooting

### "Confidence level: low" in extracted style

**Cause**: Example text too short or inconsistent

**Solution**:
- Provide a longer excerpt (2,000+ words)
- Use a complete chapter rather than fragments
- Ensure example is representative of desired style

### Generated scenes don't match the example

**Cause**: Style extraction focused on wrong patterns

**Solution**:
- Provide clearer user notes: "Focus on dialogue rhythm and sentence length"
- Try a different excerpt from the same source
- Manually edit `style_extracted.json` to emphasize specific patterns

### System messages/formatting not appearing

**Cause**: Genre-specific elements might need explicit configuration

**Solution**:
Add to user notes:
```
"This is a LitRPG with system messages. Preserve the bracketed
notification format and stat displays exactly as shown."
```

## Style Extraction Best Practices

1. **Use complete scenes**: Full narrative arcs show all style dimensions

2. **Match your genre**: Extract from the same genre you're writing
   - Don't use romance excerpts for thriller novels
   - LitRPG excerpts work for LitRPG novels

3. **Be specific in notes**: Tell the analyzer what matters most
   - "Focus on dialogue rhythm"
   - "Replicate the suspenseful pacing"
   - "Match the descriptive density"

4. **Test with a single scene first**: Generate one scene, review, adjust

5. **Edit the extracted JSON**: You can manually tweak patterns
   - Increase dialogue percentage
   - Adjust sentence length distribution
   - Add/remove disallowed words

## Example Workflow

### Complete Example: Generating a Solo Leveling-Style Novel

```bash
# 1. Start generation
/generate-novel

# 2. Choose style extraction
> Option 2: Extract style from example

# 3. Provide example
> I want the style of Solo Leveling. Here's Chapter 1:
> [paste Solo Leveling Chapter 1 text]
>
> I love: urgent pacing, short sentences during action,
> system message formatting, and cliffhanger chapter endings

# 4. Wait for style analysis
✓ Style extracted: 47 patterns identified
  - Ultra-short sentences: 15%
  - System message format: detected
  - LitRPG elements: present
  - Chapter structure: Part X format

# 5. Provide your novel concept
> A healer discovers they can steal abilities from
> monsters they defeat, becoming stronger than any Hunter

# 6. Watch the pipeline execute
✓ Concept generated: "The Forbidden Healer"
✓ Story bible: 10 characters, 15 locations
✓ Plot: 25 chapters, 73 scenes
✓ Drafting scene 1/73 (using Solo Leveling style)...

# 7. Review first scene
[Scene opens with system message, short punchy sentences,
urgent pacing - matches Solo Leveling perfectly]
```

## Files Generated

After style extraction, you'll have:

```
artifacts/novel_{timestamp}/
├── style_extracted.json          ← Complete style analysis
├── concept.json
├── worldcast.json
├── plot.json
├── scenes.json
├── drafts/
│   └── scene_*_draft.md          ← Written in extracted style
└── manuscript/
    └── {TITLE}_manuscript.md      ← Final novel in extracted style
```

## Supported Style Dimensions

The analyzer extracts patterns across:

1. **Narrative Structure**: POV, tense, voice characteristics
2. **Sentence Patterns**: Length, complexity, rhythm
3. **Paragraph Architecture**: Length, white space usage
4. **Dialogue Style**: Attribution, punctuation, character voice
5. **Description & Imagery**: Sensory balance, show vs. tell
6. **Language Patterns**: Vocabulary, disallowed words, signature phrases
7. **Pacing & Tension**: Scene structure, time handling
8. **Formatting**: Special typography, section breaks
9. **Genre-Specific**: LitRPG elements, magic systems, etc.
10. **Cultural Elements**: Honorifics, untranslated terms, cultural references

## FAQs

**Q: Can I extract style from fan translations?**
A: Yes, but quality varies. Official translations are more consistent.

**Q: How long does style extraction take?**
A: 30-90 seconds for a typical chapter (2,000-5,000 words).

**Q: Can I use poetry or screenplay formats?**
A: The analyzer is optimized for prose fiction. Other formats may produce unexpected results.

**Q: Can I extract from my own writing?**
A: Absolutely! This is great for maintaining consistency across works.

**Q: What if I want to modify the extracted style?**
A: Edit `style_extracted.json` directly. It's human-readable and well-documented.

**Q: Does this violate copyright?**
A: Style extraction analyzes patterns, not content. You're not copying the story, just the writing technique. However, consult legal advice if concerned.

## Next Steps

- Try the [Solo Leveling example](../examples/solo_leveling_style/)
- Read the [Style Analyzer Agent Documentation](../../.claude/agents/style-analyzer.md)
- Explore the [default style.yaml](../configs/style.yaml) for comparison
- Check the [complete workflow guide](./WORKFLOW_GUIDE.md)
