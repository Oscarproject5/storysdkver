"""
Custom exceptions for NovelForge SDK.
"""

from typing import Optional, Dict, Any


class NovelForgeException(Exception):
    """Base exception for all NovelForge errors."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AgentException(NovelForgeException):
    """Raised when an agent encounters an error during execution."""

    def __init__(
        self, agent_name: str, message: str, details: Optional[Dict[str, Any]] = None
    ):
        self.agent_name = agent_name
        super().__init__(f"Agent '{agent_name}': {message}", details)


class ValidationException(NovelForgeException):
    """Raised when validation fails."""

    def __init__(self, validator_type: str, issues: list, details: Optional[Dict[str, Any]] = None):
        self.validator_type = validator_type
        self.issues = issues
        super().__init__(f"Validation failed: {validator_type}", details)


class StorageException(NovelForgeException):
    """Raised when storage operations fail."""

    pass


class OrchestratorException(NovelForgeException):
    """Raised when orchestrator encounters an error."""

    pass


class ConfigurationException(NovelForgeException):
    """Raised when configuration is invalid."""

    pass
