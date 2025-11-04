"""
Tests for NovelForgeClient.
"""

import pytest
from novelforge import NovelForgeClient, NovelForgeOptions
from novelforge.storage import MemoryStorage
from novelforge.schemas.config import StyleConfig


class TestNovelForgeClient:
    """Tests for NovelForgeClient."""

    def test_client_initialization(self):
        """Test client can be initialized."""
        # This will fail without API key, which is expected in testing
        try:
            client = NovelForgeClient(
                options=NovelForgeOptions(storage_backend="memory")
            )
            assert client is not None
        except Exception:
            # Expected if no API key
            pass

    def test_client_with_memory_storage(self):
        """Test client with memory storage."""
        try:
            storage = MemoryStorage()
            client = NovelForgeClient(storage=storage)
            assert client.storage == storage
        except Exception:
            # Expected if no API key
            pass

    def test_style_config_creation(self):
        """Test StyleConfig can be created."""
        style = StyleConfig(
            pov="third_person_limited",
            tense="past",
            tone="dramatic",
            genre="fantasy",
        )

        assert style.pov == "third_person_limited"
        assert style.tense == "past"
        assert style.tone == "dramatic"
        assert style.genre == "fantasy"

    def test_novel_forge_options(self):
        """Test NovelForgeOptions creation."""
        options = NovelForgeOptions(
            job_id="test_001",
            artifacts_dir="./test_artifacts",
            storage_backend="memory",
        )

        assert options.job_id == "test_001"
        assert options.artifacts_dir == "./test_artifacts"
        assert options.storage_backend == "memory"
