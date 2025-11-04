"""
Abstract storage backend interface.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class StorageBackend(ABC):
    """
    Abstract interface for storing and retrieving artifacts.

    Implementations can use filesystem, database, or in-memory storage.
    """

    @abstractmethod
    async def save_artifact(
        self,
        project_id: str,
        key: str,
        data: Any,
        artifact_type: str = "json",
    ) -> str:
        """
        Save an artifact.

        Args:
            project_id: Unique project identifier
            key: Artifact key (e.g., "concept", "worldcast", "scene_001_001_draft")
            data: Data to save (dict for JSON, str for markdown/text)
            artifact_type: Type of artifact ("json" or "markdown")

        Returns:
            Path or identifier of saved artifact

        Raises:
            StorageException: If save fails
        """
        pass

    @abstractmethod
    async def load_artifact(
        self,
        project_id: str,
        key: str,
    ) -> Any:
        """
        Load an artifact.

        Args:
            project_id: Project identifier
            key: Artifact key

        Returns:
            Artifact data (dict for JSON, str for markdown/text)

        Raises:
            StorageException: If artifact not found or load fails
        """
        pass

    @abstractmethod
    async def artifact_exists(
        self,
        project_id: str,
        key: str,
    ) -> bool:
        """
        Check if an artifact exists.

        Args:
            project_id: Project identifier
            key: Artifact key

        Returns:
            True if artifact exists
        """
        pass

    @abstractmethod
    async def list_artifacts(
        self,
        project_id: str,
    ) -> List[str]:
        """
        List all artifact keys for a project.

        Args:
            project_id: Project identifier

        Returns:
            List of artifact keys
        """
        pass

    @abstractmethod
    async def delete_artifact(
        self,
        project_id: str,
        key: str,
    ) -> None:
        """
        Delete an artifact.

        Args:
            project_id: Project identifier
            key: Artifact key

        Raises:
            StorageException: If delete fails
        """
        pass

    @abstractmethod
    async def delete_project(
        self,
        project_id: str,
    ) -> None:
        """
        Delete all artifacts for a project.

        Args:
            project_id: Project identifier

        Raises:
            StorageException: If delete fails
        """
        pass
