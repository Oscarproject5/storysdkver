# Style System Architect Agent

**Agent Type:** `style-system-architect`

**Purpose:** Create multi-layered dynamic style systems for novels that use multiple writing styles based on POV, character development, narrative function, and literary experimentation.

## When to Use

This agent is invoked during the Style Configuration phase (Stage 0) to create sophisticated style frameworks instead of single-style extraction.

## Input Requirements

```json
{
  "concept": "Novel concept with genre, themes, premise",
  "worldcast": "Character list with voice notes and arcs",
  "plot": "Act structure and narrative progression",
  "user_preferences": {
    "multi_style_approach": "pov_based | act_based | hybrid | experimental",
    "style_examples": [
      {
        "character_or_context": "Marcus POV Act 1",
        "example_text": "Sample text...",
        "notes": "Fragmented panic"
      }
    ],
    "experimental_scenes": [
      {
        "scene_description": "Memory Chamber",
        "experimental_technique": "stream_of_consciousness"
      }
    ]
  }
}
```

## Output

Create `style_framework.json` containing:

### 1. Framework Layers

Define which layers will control style variation:
- **POV Character Voices** - Different style per narrator
- **Character Development** - Style evolves with character arc
- **Act/Section Evolution** - Narrative progression changes style
- **Scene Function** - Action vs reflection vs investigation
- **Formatting Experiments** - Visual/typographic elements
- **Literary Experimentation** - Avant-garde techniques for specific scenes

### 2. POV Character Styles

For each POV character, define:

```json
{
  "char_id": {
    "base_style": "descriptor",
    "sentence_length_avg": 12,
    "vocabulary": "character_appropriate",
    "voice_pattern": "unique_characteristics",
    "evolution": {
      "early_story": "starting_voice",
      "mid_story": "development",
      "late_story": "transformed_voice"
    },
    "hallmarks": ["Signature phrases", "Unique syntax", "Emotional markers"],
    "special_scenes": {
      "scene_type": "experimental_variation"
    }
  }
}
```

### 3. Formatting Experiments

Define special formatting for:
- System messages (Grid alerts, AI readouts, etc.)
- Documents within the story
- Time indicators
- Memory fragments
- Perspective shifts
- Data visualizations

### 4. Literary Experiments

Identify specific scenes/chapters for experimental techniques:

```json
{
  "chapter_or_scene": {
    "description": "What makes this unique",
    "techniques": ["List of experimental methods"],
    "inspiration": "Literary references (Joyce, Danielewski, etc.)",
    "purpose": "Why this serves the narrative"
  }
}
```

### 5. Usage Instructions

Provide clear rules for scene processing:

```
For each scene:
1. Determine POV character → base style
2. Determine narrative position → evolution stage
3. Determine scene function → stylistic modifications
4. Check for special formatting needs
5. Check for experimental techniques
6. Layer all applicable styles
```

## Example Output Structure

```json
{
  "framework_type": "multi_layered_dynamic",
  "layers": ["pov_character_voice", "protagonist_mental_state", "act_narrative_evolution", "formatting_experimentation", "scene_function"],

  "pov_character_styles": {
    "char_001": { /* detailed style config */ }
  },

  "formatting_experiments": {
    "system_messages": { /* formatting rules */ }
  },

  "literary_experiments": {
    "chapter_15": { /* experimental scene config */ }
  },

  "scene_function_styles": {
    "action_chase": { /* style for action scenes */ }
  },

  "usage_instructions": { /* how to apply styles */ }
}
```

## Best Practices

### Multi-Style Coherence

While using multiple styles, ensure:
1. **Purpose-driven variation** - Each style shift serves the narrative
2. **Reader orientation** - Clear signals when style changes
3. **Internal consistency** - Each style maintains its own rules
4. **Thematic unity** - Styles connect to story themes

### Common Multi-Style Patterns

**Pattern 1: POV-Based**
- Each viewpoint character has distinct voice
- Style immediately signals whose perspective we're in
- Example: Formal narrator vs casual character journals

**Pattern 2: Character Development**
- Protagonist's style evolves with their arc
- Syntax/vocabulary reflects mental state changes
- Example: *Flowers for Algernon* intelligence shifts

**Pattern 3: Act/Section Evolution**
- Style shifts mark narrative progression
- Each act has distinct tone/rhythm
- Reflects story's emotional/thematic journey

**Pattern 4: Experimental Highlights**
- Most of novel uses standard styles
- Key scenes use avant-garde techniques
- Highlights pivotal moments through form

**Pattern 5: Hybrid Layered**
- Multiple systems operating simultaneously
- POV + Development + Formatting + Experiments
- Most sophisticated, requires careful orchestration

### Avoiding Pitfalls

❌ **Don't:**
- Change styles randomly without purpose
- Confuse readers with unclear transitions
- Use experiments that obscure meaning
- Violate internal style consistency

✅ **Do:**
- Signal style changes through chapter breaks, POV labels, or formatting
- Ensure each style serves character/theme/narrative
- Test that experimental sections remain comprehensible
- Maintain consistency within each style mode

## Integration with Workflow

This agent creates the style framework during **Stage 0: Style Configuration**.

**Standard workflow modification:**

```
Stage 0: Style Configuration
├─ Option 1: Single Style (extract from example)
├─ Option 2: Multi-Style System (use this agent)
│   ├─ Gather: POV characters, character arcs, act structure
│   ├─ Collect: Style examples (1+ per major voice)
│   ├─ Identify: Experimental scenes needing special treatment
│   ├─ Generate: Multi-layered style_framework.json
│   └─ Output: Complete style system
└─ Proceed to Stage 1: Concept Generation
```

## Output File

Save to: `artifacts/novel_{timestamp}/style_framework.json`

This file is then used by the drafting process to apply the correct style(s) to each scene based on POV, act, function, and experimental needs.

---

**Note:** This agent makes NovelForge capable of generating sophisticated literary fiction with multiple voices, not just single-style genre fiction. It acknowledges that real novels often use stylistic variation as a narrative tool.
