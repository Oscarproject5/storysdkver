"""
In-memory storage backend for testing.
"""

from typing import Any, Dict, List
from novelforge.storage.base import StorageBackend
from novelforge.exceptions import StorageException


class MemoryStorage(StorageBackend):
    """
    In-memory storage backend.

    Useful for testing and development. All data is lost when the process ends.
    """

    def __init__(self):
        """Initialize in-memory storage."""
        self._storage: Dict[str, Dict[str, Any]] = {}

    async def save_artifact(
        self,
        project_id: str,
        key: str,
        data: Any,
        artifact_type: str = "json",
    ) -> str:
        """Save an artifact to memory."""
        if project_id not in self._storage:
            self._storage[project_id] = {}

        self._storage[project_id][key] = data
        return f"memory://{project_id}/{key}"

    async def load_artifact(
        self,
        project_id: str,
        key: str,
    ) -> Any:
        """Load an artifact from memory."""
        if project_id not in self._storage or key not in self._storage[project_id]:
            raise StorageException(
                f"Artifact '{key}' not found for project '{project_id}'"
            )

        return self._storage[project_id][key]

    async def artifact_exists(
        self,
        project_id: str,
        key: str,
    ) -> bool:
        """Check if an artifact exists in memory."""
        return project_id in self._storage and key in self._storage[project_id]

    async def list_artifacts(
        self,
        project_id: str,
    ) -> List[str]:
        """List all artifact keys for a project."""
        if project_id not in self._storage:
            return []

        return sorted(self._storage[project_id].keys())

    async def delete_artifact(
        self,
        project_id: str,
        key: str,
    ) -> None:
        """Delete an artifact from memory."""
        if project_id not in self._storage or key not in self._storage[project_id]:
            raise StorageException(
                f"Artifact '{key}' not found for project '{project_id}'"
            )

        del self._storage[project_id][key]

    async def delete_project(
        self,
        project_id: str,
    ) -> None:
        """Delete all artifacts for a project."""
        if project_id in self._storage:
            del self._storage[project_id]
