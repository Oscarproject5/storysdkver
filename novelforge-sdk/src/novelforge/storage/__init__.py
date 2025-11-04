"""
Storage backends for artifact persistence.
"""

from novelforge.storage.base import StorageBackend
from novelforge.storage.filesystem import FilesystemStorage
from novelforge.storage.memory import MemoryStorage

__all__ = [
    "StorageBackend",
    "FilesystemStorage",
    "MemoryStorage",
]
