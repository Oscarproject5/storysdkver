"""
NovelForge SDK
===============

Async-first Python SDK for automated novel generation using specialized AI agents.

Example usage:
    >>> from novelforge import NovelForgeClient, StyleConfig
    >>>
    >>> async def generate_novel():
    >>>     client = NovelForgeClient()
    >>>
    >>>     # Method 1: Simple execution
    >>>     result = await client.generate_novel(
    >>>         user_prompt="A memory thief discovers she's stealing her own past"
    >>>     )
    >>>
    >>>     # Method 2: Streaming progress
    >>>     async for event in client.generate_novel_stream(user_prompt="..."):
    >>>         print(f"{event.type}: {event.message}")
"""

__version__ = "0.1.0"

from novelforge.client import NovelForgeClient
from novelforge.schemas.config import StyleConfig, RubricConfig, NovelForgeOptions
from novelforge.schemas.events import ProgressEvent, EventType
from novelforge.exceptions import (
    NovelForgeException,
    AgentException,
    ValidationException,
    StorageException,
)

__all__ = [
    "NovelForgeClient",
    "StyleConfig",
    "RubricConfig",
    "NovelForgeOptions",
    "ProgressEvent",
    "EventType",
    "NovelForgeException",
    "AgentException",
    "ValidationException",
    "StorageException",
]
