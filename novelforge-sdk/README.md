# NovelForge SDK

**Async-first Python SDK for automated novel generation using specialized AI agents.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- **Async-First Architecture** - Built on asyncio for high performance
- **Streaming Progress** - Real-time updates during generation
- **Type-Safe** - Comprehensive Pydantic models throughout
- **Modular Agents** - Specialized agents for each stage of novel creation
- **Flexible Storage** - Filesystem or in-memory backends
- **Easy to Use** - Simple API with sensible defaults

## Installation

```bash
pip install novelforge-sdk
```

Or install from source:

```bash
git clone https://github.com/novelforge/novelforge-sdk.git
cd novelforge-sdk
pip install -e .
```

## Quick Start

### Basic Usage

```python
import asyncio
from novelforge import NovelForgeClient

async def main():
    # Initialize client
    client = NovelForgeClient()

    # Generate concept
    result = await client.generate_concept(
        user_prompt="A memory thief discovers she's stealing her own past"
    )

    concept = result["concept"]
    print(f"Genre: {concept['genre']}")
    print(f"Premise: {concept['premise']}")

asyncio.run(main())
```

### Streaming Progress

```python
import asyncio
from novelforge import NovelForgeClient

async def main():
    client = NovelForgeClient()

    # Stream progress events
    async for event in client.generate_concept_stream(
        user_prompt="A detective story in Victorian London"
    ):
        print(f"{event.type}: {event.message}")

asyncio.run(main())
```

### Custom Configuration

```python
from novelforge import NovelForgeClient, NovelForgeOptions, StyleConfig

# Configure style
style = StyleConfig(
    pov="third_person_limited",
    tense="past",
    tone="dramatic",
    genre="fantasy",
    target_length=80000,
)

# Create client with custom options
options = NovelForgeOptions(
    job_id="my_novel_001",
    style=style,
    artifacts_dir="./my_novels",
)

client = NovelForgeClient(options=options)
```

## Architecture

The SDK is organized into 10 specialized agents, each responsible for one stage of novel generation:

```
┌─────────────────────────────────────┐
│         NovelForgeClient            │
└─────────────────────────────────────┘
              │
              ├─► ConceptAgent        ✓ (Generates story concept)
              ├─► WorldCastAgent      ✓ (Builds story bible)
              ├─► PlotArchitectAgent  ✓ (Creates plot structure)
              ├─► ScenePlannerAgent   ✓ (Plans individual scenes)
              ├─► DraftAgent          ✓ (Writes prose)
              ├─► ContinuityAgent     ✓ (Checks consistency)
              ├─► LineEditorAgent     ✓ (Polishes prose)
              ├─► SensitivityAgent    ✓ (Validates style)
              ├─► GraderAgent         ✓ (Scores quality)
              └─► PackagerAgent       ✓ (Compiles manuscript)

All agents are implemented and ready to use!
```

## Agents

All 10 agents are now implemented and ready to use!

### 1. ConceptAgent ✓

Generates initial story concept including premise, genre, tone, themes, and tagline.

**Input:** `user_prompt` (User's story idea)
**Output:** `concept` (Concept model)

### 2. WorldCastAgent ✓

Builds comprehensive story bible with characters, locations, timeline, world rules, and glossary.

**Input:** `concept`
**Output:** `worldcast` (WorldCast model)

### 3. PlotArchitectAgent ✓

Creates detailed plot outline with 3-act structure, beats, and key plot points.

**Input:** `concept`, `worldcast`
**Output:** `plot` (PlotOutline model with acts, beats, key moments)

### 4. ScenePlannerAgent ✓

Converts plot beats into detailed scene cards with goal/conflict/outcome structure.

**Input:** `plot`, `worldcast`
**Output:** `scenes` (ScenePlan with all scene cards)

### 5. DraftAgent ✓

Writes vivid, engaging prose from scene cards (800-3000 words per scene).

**Input:** `scene_card`, `worldcast`, `style_config`
**Output:** `content` (Scene prose in markdown), `word_count`

### 6. ContinuityAgent ✓

Checks scenes for timeline errors, POV breaks, character inconsistencies, and contradictions.

**Input:** `scene_content`, `scene_card`, `worldcast`
**Output:** `validation_report` (Issues found with severity levels)

### 7. LineEditorAgent ✓

Polishes prose for clarity, flow, and style while fixing continuity issues.

**Input:** `scene_content`, `continuity_report`, `style_config`
**Output:** `content` (Edited prose), `word_count`

### 8. SensitivityAgent ✓

Validates style compliance, flags disallowed words, checks tense/POV consistency.

**Input:** `scene_content`, `style_config`
**Output:** `validation_report` (Style violations found)

### 9. GraderAgent ✓

Scores scenes using weighted rubric (clarity, stakes, pacing, continuity, voice, dialogue, description, grammar).

**Input:** `scene_content`, `rubric_config`, `continuity_report`, `sensitivity_report`
**Output:** `grade_report` (Score 0-100, pass/fail, detailed feedback)

### 10. PackagerAgent ✓

Compiles all approved scenes into complete manuscript with metadata and story bible.

**Input:** `concept`, `worldcast`, `scene_files`
**Output:** `manuscript` (Complete novel), `metadata`, `story_bible`

## Progress Events

The SDK emits progress events during execution:

| Event Type | Description |
|------------|-------------|
| `agent_start` | Agent begins execution |
| `agent_progress` | Intermediate progress update |
| `agent_complete` | Agent finishes successfully |
| `error` | An error occurred |

Each event includes:
- `timestamp`: When the event occurred
- `type`: Event type
- `message`: Human-readable message
- `progress`: Optional progress value (0.0 to 1.0)
- `metadata`: Additional context

## Storage Backends

### FilesystemStorage (Default)

Stores artifacts as JSON and Markdown files:

```
artifacts/
  {project_id}/
    concept.json
    worldcast.json
    drafts/
      scene_001_001_draft.md
    reports/
      scene_001_001_grade.json
```

### MemoryStorage

In-memory storage for testing (data is lost when process ends):

```python
from novelforge import NovelForgeClient
from novelforge.storage import MemoryStorage

client = NovelForgeClient(storage=MemoryStorage())
```

## Configuration

### StyleConfig

Controls narrative style and constraints:

```python
from novelforge import StyleConfig

style = StyleConfig(
    pov="third_person_limited",     # POV style
    tense="past",                     # Narrative tense
    tone="dramatic",                  # Overall tone
    genre="fantasy",                  # Genre
    disallowed_words=["suddenly"],    # Words to avoid
    target_length=80000,              # Target word count
)
```

### RubricConfig

Defines quality grading criteria:

```python
from novelforge import RubricConfig

rubric = RubricConfig(
    weights={
        "clarity": 15.0,
        "stakes": 15.0,
        "pacing": 15.0,
        "continuity": 20.0,
        "voice": 10.0,
        "dialogue": 10.0,
        "description": 10.0,
        "grammar": 5.0,
    },
    pass_threshold=78.0,      # Minimum score to pass
    max_revision_loops=3,     # Max revisions per scene
)
```

## API Reference

### NovelForgeClient

Main client class for novel generation.

#### Methods

**`__init__(options=None, storage=None)`**
- Initialize the client
- `options`: NovelForgeOptions (optional)
- `storage`: StorageBackend (optional)

**`async generate_concept(user_prompt, project_id=None)`**
- Generate story concept
- Returns: `dict` with `concept` key

**`async generate_concept_stream(user_prompt, project_id=None)`**
- Generate concept with streaming progress
- Yields: `ProgressEvent` objects

**`async generate_worldcast(concept, project_id=None)`**
- Generate story bible
- Returns: `dict` with `worldcast` key

**`async generate_worldcast_stream(concept, project_id=None)`**
- Generate worldcast with streaming progress
- Yields: `ProgressEvent` objects

**`async load_artifact(project_id, key)`**
- Load artifact from storage
- Returns: Artifact data

**`async list_artifacts(project_id)`**
- List all artifacts for a project
- Returns: List of artifact keys

## Examples

See the `examples/` directory for complete examples:

- `basic_usage.py` - Simple concept and worldcast generation
- `streaming_progress.py` - Real-time progress updates
- `complete_workflow.py` - **NEW!** Full pipeline from concept to manuscript using all 10 agents

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/novelforge/novelforge-sdk.git
cd novelforge-sdk

# Install development dependencies
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type checking
mypy src/
```

## Requirements

- Python 3.11+
- Anthropic API key (set `ANTHROPIC_API_KEY` environment variable)

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Roadmap

**Phase 1 (Complete ✓):** Core SDK with ConceptAgent and WorldCastAgent

**Phase 2 (Complete ✓):** Complete agent implementation
- ✓ PlotArchitectAgent, ScenePlannerAgent, DraftAgent
- ✓ ContinuityAgent, LineEditorAgent
- ✓ SensitivityAgent, GraderAgent, PackagerAgent
- ✓ All 10 agents fully functional

**Phase 3 (Next):** Advanced features & Backend
- AsyncOrchestrator for complete workflow automation
- Revision loops with quality gates
- FastAPI backend with REST API + SSE streaming
- PostgreSQL database for multi-user support

**Phase 4 (Future):** Frontend & Polish
- Next.js conversational UI
- Live manuscript editor
- Real-time progress monitor
- Style extraction from example text
- Export formats (EPUB, PDF)

## Support

- **Documentation:** https://docs.novelforge.dev
- **Issues:** https://github.com/novelforge/novelforge-sdk/issues
- **Discussions:** https://github.com/novelforge/novelforge-sdk/discussions

## Acknowledgments

Built with [Claude](https://claude.ai) by Anthropic.

---

**Happy Novel Writing! 📚✨**
