"""
Filesystem-based storage backend.
"""

import json
import os
from pathlib import Path
from typing import Any, List
import aiofiles
import aiofiles.os
from novelforge.storage.base import StorageBackend
from novelforge.exceptions import StorageException


class FilesystemStorage(StorageBackend):
    """
    Filesystem-based storage backend.

    Stores artifacts as JSON or markdown files in a directory structure:
    artifacts_dir/
        {project_id}/
            concept.json
            worldcast.json
            plot.json
            scenes.json
            drafts/
                scene_001_001_draft.md
                scene_001_001_edited.md
            reports/
                scene_001_001_continuity.json
                scene_001_001_grade.json
    """

    def __init__(self, artifacts_dir: str = "./artifacts"):
        """
        Initialize filesystem storage.

        Args:
            artifacts_dir: Base directory for storing artifacts
        """
        self.artifacts_dir = Path(artifacts_dir)

    def _get_artifact_path(self, project_id: str, key: str, artifact_type: str) -> Path:
        """Get the file path for an artifact."""
        project_dir = self.artifacts_dir / project_id

        # Determine subdirectory based on key patterns
        if key.startswith("scene_") and ("_draft" in key or "_edited" in key):
            subdir = project_dir / "drafts"
            ext = ".md"
        elif key.endswith("_continuity") or key.endswith("_grade") or key.endswith("_sensitivity"):
            subdir = project_dir / "reports"
            ext = ".json"
        else:
            subdir = project_dir
            ext = ".json" if artifact_type == "json" else ".md"

        return subdir / f"{key}{ext}"

    async def save_artifact(
        self,
        project_id: str,
        key: str,
        data: Any,
        artifact_type: str = "json",
    ) -> str:
        """Save an artifact to the filesystem."""
        try:
            path = self._get_artifact_path(project_id, key, artifact_type)

            # Create parent directories
            await aiofiles.os.makedirs(path.parent, exist_ok=True)

            # Write data
            async with aiofiles.open(path, 'w', encoding='utf-8') as f:
                if artifact_type == "json":
                    await f.write(json.dumps(data, indent=2, ensure_ascii=False))
                else:
                    await f.write(data if isinstance(data, str) else str(data))

            return str(path)

        except Exception as e:
            raise StorageException(
                f"Failed to save artifact '{key}' for project '{project_id}': {str(e)}"
            ) from e

    async def load_artifact(
        self,
        project_id: str,
        key: str,
    ) -> Any:
        """Load an artifact from the filesystem."""
        # Try both JSON and markdown extensions
        for artifact_type in ["json", "markdown"]:
            path = self._get_artifact_path(project_id, key, artifact_type)

            if await aiofiles.os.path.exists(path):
                try:
                    async with aiofiles.open(path, 'r', encoding='utf-8') as f:
                        content = await f.read()

                    if artifact_type == "json":
                        return json.loads(content)
                    else:
                        return content

                except Exception as e:
                    raise StorageException(
                        f"Failed to load artifact '{key}' for project '{project_id}': {str(e)}"
                    ) from e

        raise StorageException(
            f"Artifact '{key}' not found for project '{project_id}'"
        )

    async def artifact_exists(
        self,
        project_id: str,
        key: str,
    ) -> bool:
        """Check if an artifact exists."""
        for artifact_type in ["json", "markdown"]:
            path = self._get_artifact_path(project_id, key, artifact_type)
            if await aiofiles.os.path.exists(path):
                return True
        return False

    async def list_artifacts(
        self,
        project_id: str,
    ) -> List[str]:
        """List all artifact keys for a project."""
        project_dir = self.artifacts_dir / project_id

        if not await aiofiles.os.path.exists(project_dir):
            return []

        artifacts = []

        async def scan_directory(directory: Path, prefix: str = ""):
            """Recursively scan directory for artifacts."""
            try:
                for entry in await aiofiles.os.listdir(directory):
                    entry_path = directory / entry

                    if await aiofiles.os.path.isfile(entry_path):
                        # Extract key from filename (remove extension)
                        name = entry_path.stem
                        if prefix:
                            key = f"{prefix}/{name}"
                        else:
                            key = name
                        artifacts.append(key)

                    elif await aiofiles.os.path.isdir(entry_path):
                        # Recurse into subdirectories
                        await scan_directory(entry_path, entry)
            except:
                pass  # Ignore inaccessible directories

        await scan_directory(project_dir)
        return sorted(artifacts)

    async def delete_artifact(
        self,
        project_id: str,
        key: str,
    ) -> None:
        """Delete an artifact."""
        for artifact_type in ["json", "markdown"]:
            path = self._get_artifact_path(project_id, key, artifact_type)

            if await aiofiles.os.path.exists(path):
                try:
                    await aiofiles.os.remove(path)
                    return
                except Exception as e:
                    raise StorageException(
                        f"Failed to delete artifact '{key}' for project '{project_id}': {str(e)}"
                    ) from e

        raise StorageException(
            f"Artifact '{key}' not found for project '{project_id}'"
        )

    async def delete_project(
        self,
        project_id: str,
    ) -> None:
        """Delete all artifacts for a project."""
        project_dir = self.artifacts_dir / project_id

        if not await aiofiles.os.path.exists(project_dir):
            return

        try:
            import shutil
            await aiofiles.os.rmdir(project_dir) if not os.listdir(project_dir) else shutil.rmtree(project_dir)
        except Exception as e:
            raise StorageException(
                f"Failed to delete project '{project_id}': {str(e)}"
            ) from e
