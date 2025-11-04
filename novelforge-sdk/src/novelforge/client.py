"""
Main NovelForge client for novel generation.
"""

import os
import uuid
from typing import Optional, AsyncGenerator
from anthropic import AsyncAnthropic
from novelforge.agents.concept import ConceptAgent
from novelforge.agents.worldcast import WorldCastAgent
from novelforge.schemas.config import NovelForgeOptions
from novelforge.schemas.events import ProgressEvent
from novelforge.storage import StorageBackend, FilesystemStorage, MemoryStorage
from novelforge.exceptions import NovelForgeException


class NovelForgeClient:
    """
    Main client for NovelForge SDK.

    Provides high-level interface for novel generation with streaming progress support.

    Example usage:
        >>> client = NovelForgeClient()
        >>>
        >>> # Simple execution
        >>> result = await client.generate_concept(user_prompt="A memory thief story")
        >>>
        >>> # Streaming execution
        >>> async for event in client.generate_concept_stream(user_prompt="..."):
        >>>     print(f"{event.type}: {event.message}")
    """

    def __init__(
        self,
        options: Optional[NovelForgeOptions] = None,
        storage: Optional[StorageBackend] = None,
    ):
        """
        Initialize NovelForge client.

        Args:
            options: Configuration options (uses defaults if not provided)
            storage: Storage backend (defaults to FilesystemStorage)
        """
        self.options = options or NovelForgeOptions()

        # Set up Anthropic client
        api_key = self.options.api_key or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise NovelForgeException(
                "Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable or pass api_key in options."
            )

        self.anthropic = AsyncAnthropic(api_key=api_key)

        # Set up storage
        if storage:
            self.storage = storage
        elif self.options.storage_backend == "memory":
            self.storage = MemoryStorage()
        else:
            self.storage = FilesystemStorage(artifacts_dir=self.options.artifacts_dir)

        # Initialize all agents
        self.concept_agent = ConceptAgent(self.anthropic, model=self.options.model)
        self.worldcast_agent = WorldCastAgent(self.anthropic, model=self.options.model)

        # Import remaining agents
        from novelforge.agents.plotarchitect import PlotArchitectAgent
        from novelforge.agents.sceneplanner import ScenePlannerAgent
        from novelforge.agents.draft import DraftAgent
        from novelforge.agents.continuity import ContinuityAgent
        from novelforge.agents.lineeditor import LineEditorAgent
        from novelforge.agents.sensitivity import SensitivityAgent
        from novelforge.agents.grader import GraderAgent
        from novelforge.agents.packager import PackagerAgent

        self.plotarchitect_agent = PlotArchitectAgent(self.anthropic, model=self.options.model)
        self.sceneplanner_agent = ScenePlannerAgent(self.anthropic, model=self.options.model)
        self.draft_agent = DraftAgent(self.anthropic, model=self.options.model)
        self.continuity_agent = ContinuityAgent(self.anthropic, model=self.options.model)
        self.lineeditor_agent = LineEditorAgent(self.anthropic, model=self.options.model)
        self.sensitivity_agent = SensitivityAgent(self.anthropic, model=self.options.model)
        self.grader_agent = GraderAgent(self.anthropic, model=self.options.model)
        self.packager_agent = PackagerAgent(self.anthropic, model=self.options.model)

    async def generate_concept(
        self,
        user_prompt: str,
        project_id: Optional[str] = None,
    ) -> dict:
        """
        Generate a story concept.

        Args:
            user_prompt: User's story idea
            project_id: Optional project ID (auto-generated if not provided)

        Returns:
            Dictionary with 'concept' key containing Concept model
        """
        project_id = project_id or self.options.job_id or f"novel_{uuid.uuid4().hex[:8]}"

        # Execute concept agent
        result = await self.concept_agent.execute(
            inputs={
                "user_prompt": user_prompt,
                "style_config": self.options.style,
            }
        )

        # Save to storage
        if self.options.save_intermediate:
            await self.storage.save_artifact(
                project_id=project_id,
                key="concept",
                data=result["concept"],
                artifact_type="json",
            )

        return result

    async def generate_concept_stream(
        self,
        user_prompt: str,
        project_id: Optional[str] = None,
    ) -> AsyncGenerator[ProgressEvent, None]:
        """
        Generate a story concept with streaming progress.

        Args:
            user_prompt: User's story idea
            project_id: Optional project ID

        Yields:
            ProgressEvent: Progress updates during generation
        """
        project_id = project_id or self.options.job_id or f"novel_{uuid.uuid4().hex[:8]}"

        # Stream from concept agent
        async for event in self.concept_agent.execute_stream(
            inputs={
                "user_prompt": user_prompt,
                "style_config": self.options.style,
            }
        ):
            # Update event with project ID
            event.project_id = project_id
            yield event

            # Save result when complete
            if event.type == "agent_complete" and self.options.save_intermediate:
                await self.storage.save_artifact(
                    project_id=project_id,
                    key="concept",
                    data=event.metadata["result"]["concept"],
                    artifact_type="json",
                )

    async def generate_worldcast(
        self,
        concept: dict,
        project_id: Optional[str] = None,
    ) -> dict:
        """
        Generate story bible (worldcast).

        Args:
            concept: Concept model or dict
            project_id: Optional project ID

        Returns:
            Dictionary with 'worldcast' key containing WorldCast model
        """
        project_id = project_id or self.options.job_id or f"novel_{uuid.uuid4().hex[:8]}"

        # Execute worldcast agent
        result = await self.worldcast_agent.execute(
            inputs={
                "concept": concept,
                "style_config": self.options.style,
            }
        )

        # Save to storage
        if self.options.save_intermediate:
            await self.storage.save_artifact(
                project_id=project_id,
                key="worldcast",
                data=result["worldcast"],
                artifact_type="json",
            )

        return result

    async def generate_worldcast_stream(
        self,
        concept: dict,
        project_id: Optional[str] = None,
    ) -> AsyncGenerator[ProgressEvent, None]:
        """
        Generate story bible with streaming progress.

        Args:
            concept: Concept model or dict
            project_id: Optional project ID

        Yields:
            ProgressEvent: Progress updates during generation
        """
        project_id = project_id or self.options.job_id or f"novel_{uuid.uuid4().hex[:8]}"

        # Stream from worldcast agent
        async for event in self.worldcast_agent.execute_stream(
            inputs={
                "concept": concept,
                "style_config": self.options.style,
            }
        ):
            # Update event with project ID
            event.project_id = project_id
            yield event

            # Save result when complete
            if event.type == "agent_complete" and self.options.save_intermediate:
                await self.storage.save_artifact(
                    project_id=project_id,
                    key="worldcast",
                    data=event.metadata["result"]["worldcast"],
                    artifact_type="json",
                )

    async def load_artifact(
        self,
        project_id: str,
        key: str,
    ) -> dict:
        """
        Load an artifact from storage.

        Args:
            project_id: Project ID
            key: Artifact key

        Returns:
            Artifact data
        """
        return await self.storage.load_artifact(project_id, key)

    async def list_artifacts(
        self,
        project_id: str,
    ) -> list[str]:
        """
        List all artifacts for a project.

        Args:
            project_id: Project ID

        Returns:
            List of artifact keys
        """
        return await self.storage.list_artifacts(project_id)
