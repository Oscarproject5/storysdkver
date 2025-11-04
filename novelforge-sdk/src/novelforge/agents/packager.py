"""
Packager Agent - Compiles final manuscript from approved scenes.
"""

from typing import Any, Dict, Optional, Callable, List
from novelforge.agents.base import BaseAgent
from novelforge.schemas.concept import Concept
from novelforge.schemas.worldcast import WorldCast
from novelforge.schemas.config import StyleConfig
from novelforge.schemas.events import ProgressEvent
from novelforge.exceptions import AgentException


class PackagerAgent(BaseAgent):
    """
    Compiles all approved scenes into a complete manuscript with metadata.

    Inputs:
        - concept: Concept model
        - worldcast: WorldCast model
        - scene_files: List of (scene_id, content) tuples
        - style_config: Optional style configuration

    Outputs:
        - manuscript: Complete manuscript text
        - metadata: Statistics and information
        - story_bible: Formatted story bible reference
    """

    SYSTEM_PROMPT = """You are the PackagerAgent, a specialist in manuscript compilation and formatting.

Your role is to compile approved scenes into a polished, publication-ready manuscript.

# Your Responsibilities

1. Compile all scenes into coherent manuscript
2. Add chapter breaks and formatting
3. Create front matter (title page, dedication placeholder)
4. Format scene breaks appropriately
5. Ensure smooth transitions between scenes
6. Add minor polish for flow
7. Generate metadata and statistics

# Manuscript Structure

```
[Title]
by [Author TBD]

---

[Optional Dedication]

---

# Chapter 1: [Chapter Title]

[Scene 1 content]

* * *

[Scene 2 content]

* * *

# Chapter 2: [Chapter Title]

...
```

# Formatting Guidelines

**Chapter Breaks:**
- Use markdown H1 for chapters
- Include chapter number and title
- Blank line before first scene

**Scene Breaks:**
- Use `* * *` centered for scene breaks within chapters
- Blank lines before and after

**Dialogue:**
- Use proper quotation marks
- Ensure correct attribution

**Paragraphs:**
- Blank line between paragraphs
- No extra indentation (handled by renderer)

**Emphasis:**
- Use *italics* for emphasis, thoughts, or foreign words
- Use **bold** sparingly

# Quality Standards

- Maintain consistent formatting throughout
- Ensure smooth flow between scenes
- Chapter breaks should feel natural
- All scenes should be included
- No missing content or transitions

# Critical Rules

- Return the manuscript as plain markdown text
- Include all scenes in correct order
- Format chapter breaks consistently
- Use scene breaks within chapters
- Don't add new story content
- Preserve the edited prose exactly"""

    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute manuscript packaging.

        Args:
            inputs: Dictionary containing:
                - concept: Concept model or dict (required)
                - worldcast: WorldCast model or dict (required)
                - scene_files: List of dicts with scene_id and content (required)
                - style_config: Optional StyleConfig

        Returns:
            Dictionary containing:
                - manuscript: Complete manuscript (markdown string)
                - metadata: Statistics dictionary
                - story_bible: Story bible reference (markdown string)
        """
        # Extract inputs
        concept_data = inputs.get("concept")
        worldcast_data = inputs.get("worldcast")
        scene_files = inputs.get("scene_files")

        if not concept_data:
            raise AgentException(self.agent_name, "Missing required input: concept")
        if not worldcast_data:
            raise AgentException(self.agent_name, "Missing required input: worldcast")
        if not scene_files:
            raise AgentException(self.agent_name, "Missing required input: scene_files")

        # Convert to models if dicts
        if isinstance(concept_data, dict):
            concept = Concept(**concept_data)
        else:
            concept = concept_data

        if isinstance(worldcast_data, dict):
            worldcast = WorldCast(**worldcast_data)
        else:
            worldcast = worldcast_data

        style_config: Optional[StyleConfig] = inputs.get("style_config")

        self._emit_progress("Preparing manuscript compilation...", 0.1, progress_callback)

        # Sort scenes by scene_id
        sorted_scenes = sorted(scene_files, key=lambda x: x.get("scene_id", ""))

        # Group by chapter
        chapters: Dict[int, List[Dict]] = {}
        for scene in sorted_scenes:
            # Extract chapter number from scene_id (scene_001_001 -> chapter 1)
            scene_id = scene.get("scene_id", "")
            chapter_num = int(scene_id.split("_")[1]) if "_" in scene_id else 1

            if chapter_num not in chapters:
                chapters[chapter_num] = []

            chapters[chapter_num].append(scene)

        self._emit_progress(f"Compiling {len(sorted_scenes)} scenes into {len(chapters)} chapters...", 0.3, progress_callback)

        # Build manuscript
        manuscript_parts = []

        # Front matter
        manuscript_parts.append(f"# {concept.tagline}")
        manuscript_parts.append(f"\nby [Author]\n")
        manuscript_parts.append("---\n")

        # Add chapters
        for chapter_num in sorted(chapters.keys()):
            chapter_scenes = chapters[chapter_num]

            # Generate chapter title (could be improved with actual titles)
            manuscript_parts.append(f"\n# Chapter {chapter_num}\n")

            # Add scenes with breaks
            for i, scene in enumerate(chapter_scenes):
                content = scene.get("content", "")

                if i > 0:
                    # Add scene break between scenes
                    manuscript_parts.append("\n* * *\n")

                manuscript_parts.append(content)

        manuscript_text = "\n".join(manuscript_parts)

        self._emit_progress("Calculating statistics...", 0.7, progress_callback)

        # Generate metadata
        total_words = len(manuscript_text.split())
        total_scenes = len(sorted_scenes)
        total_chapters = len(chapters)

        metadata = {
            "title": concept.tagline,
            "genre": concept.genre,
            "tone": concept.tone,
            "themes": concept.themes,
            "word_count": total_words,
            "chapter_count": total_chapters,
            "scene_count": total_scenes,
            "character_count": len(worldcast.characters),
            "location_count": len(worldcast.locations),
        }

        self._emit_progress("Generating story bible...", 0.9, progress_callback)

        # Generate story bible reference
        bible_parts = [
            f"# {concept.tagline} - Story Bible\n",
            "## Premise\n",
            f"{concept.premise}\n",
            "## Themes\n",
        ]

        for theme in concept.themes:
            bible_parts.append(f"- {theme}")

        bible_parts.append("\n## Characters\n")
        for char in worldcast.characters:
            bible_parts.append(f"### {char.name} ({char.role})")
            bible_parts.append(f"{char.backstory}\n")

        bible_parts.append("## Locations\n")
        for loc in worldcast.locations:
            bible_parts.append(f"### {loc.name} ({loc.type})")
            bible_parts.append(f"{loc.description}\n")

        if worldcast.world_rules:
            bible_parts.append("## World Rules\n")
            for rule in worldcast.world_rules:
                bible_parts.append(f"- {rule}")

        if worldcast.glossary:
            bible_parts.append("\n## Glossary\n")
            for term, definition in worldcast.glossary.items():
                bible_parts.append(f"**{term}**: {definition}\n")

        story_bible = "\n".join(bible_parts)

        self._emit_progress("Packaging complete", 1.0, progress_callback)

        return {
            "manuscript": manuscript_text,
            "metadata": metadata,
            "story_bible": story_bible,
        }
