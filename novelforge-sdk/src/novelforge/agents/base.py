"""
Base agent class for all NovelForge agents.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Callable, AsyncGenerator
from anthropic import AsyncAnthropic
from novelforge.schemas.events import ProgressEvent, EventType
from novelforge.exceptions import AgentException


class BaseAgent(ABC):
    """
    Abstract base class for all NovelForge agents.

    Each agent is responsible for a specific stage of novel generation and emits
    progress events for streaming updates.
    """

    def __init__(
        self,
        client: AsyncAnthropic,
        model: str = "claude-sonnet-4-5-20250929",
        agent_name: Optional[str] = None,
    ):
        """
        Initialize the agent.

        Args:
            client: Anthropic async client for API calls
            model: Claude model to use
            agent_name: Optional custom agent name (defaults to class name)
        """
        self.client = client
        self.model = model
        self.agent_name = agent_name or self.__class__.__name__.replace("Agent", "").lower()

    @abstractmethod
    async def execute(
        self,
        inputs: Dict[str, Any],
        progress_callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute the agent's core logic.

        Args:
            inputs: Input data for the agent
            progress_callback: Optional callback for progress updates

        Returns:
            Output data from the agent

        Raises:
            AgentException: If execution fails
        """
        pass

    async def execute_stream(
        self,
        inputs: Dict[str, Any],
    ) -> AsyncGenerator[ProgressEvent, None]:
        """
        Execute the agent with streaming progress events.

        Args:
            inputs: Input data for the agent

        Yields:
            ProgressEvent: Progress updates during execution

        Raises:
            AgentException: If execution fails
        """
        # Emit start event
        yield ProgressEvent(
            type=EventType.AGENT_START,
            agent=self.agent_name,
            message=f"Starting {self.agent_name}...",
            progress=0.0,
        )

        try:
            # Execute with progress callback that yields events
            events = []

            def callback(event: ProgressEvent) -> None:
                events.append(event)

            # Run the execution
            result = await self.execute(inputs, progress_callback=callback)

            # Yield any intermediate events captured
            for event in events:
                yield event

            # Emit completion event
            yield ProgressEvent(
                type=EventType.AGENT_COMPLETE,
                agent=self.agent_name,
                message=f"{self.agent_name} completed successfully",
                progress=1.0,
                metadata={"result": result},
            )

        except Exception as e:
            # Emit error event
            yield ProgressEvent(
                type=EventType.ERROR,
                agent=self.agent_name,
                message=f"Error in {self.agent_name}: {str(e)}",
                metadata={"error": str(e), "error_type": type(e).__name__},
            )
            raise AgentException(self.agent_name, str(e)) from e

    async def _call_claude(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> str:
        """
        Make an API call to Claude.

        Args:
            system_prompt: System prompt defining the agent's role
            user_prompt: User prompt with the specific task
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response

        Returns:
            Claude's response text

        Raises:
            AgentException: If API call fails
        """
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )

            # Extract text from response
            return response.content[0].text

        except Exception as e:
            raise AgentException(
                self.agent_name,
                f"Claude API call failed: {str(e)}",
                details={"system_prompt": system_prompt[:200], "user_prompt": user_prompt[:200]},
            ) from e

    def _emit_progress(
        self,
        message: str,
        progress: Optional[float] = None,
        callback: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> None:
        """
        Emit a progress event if callback is provided.

        Args:
            message: Progress message
            progress: Optional progress value (0.0 to 1.0)
            callback: Optional progress callback
        """
        if callback:
            event = ProgressEvent(
                type=EventType.AGENT_PROGRESS,
                agent=self.agent_name,
                message=message,
                progress=progress,
            )
            callback(event)
