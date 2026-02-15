"""
Streaming chat client wrapper for Cohere's V2 API.

Provides a simplified interface around Cohere's ClientV2 for streaming
chat completions via Server-Sent Events (SSE). Handles client initialization,
request configuration, and stream lifecycle management.
"""

import logging
import os
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Sequence

import cohere

logger = logging.getLogger(__name__)


@dataclass
class ChatRequest:
    """Configuration for a streaming chat request.

    Attributes:
        model: Cohere model name (e.g., "command-a-03-2025").
        messages: List of message dicts with "role" and "content" keys.
        temperature: Sampling temperature (0.0-1.0). Defaults to 0.3.
        max_tokens: Maximum tokens to generate. None uses model default.
        system_prompt: Optional system message prepended to the conversation.
        stop_sequences: Sequences that stop generation when encountered.
    """

    model: str = "command-a-03-2025"
    messages: List[Dict[str, str]] = field(default_factory=list)
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    system_prompt: Optional[str] = None
    stop_sequences: Optional[List[str]] = None


class StreamingChatClient:
    """High-level client for streaming chat with Cohere models.

    Wraps Cohere's ClientV2 to provide a clean interface for streaming
    chat completions. Supports configurable model parameters, system
    prompts, and multi-turn conversations.

    Args:
        api_key: Cohere API key. Falls back to CO_API_KEY or COHERE_API_KEY
            environment variables if not provided.
        timeout: Request timeout in seconds. Defaults to 300 for streaming.
        base_url: Override the default Cohere API base URL.

    Example:
        >>> client = StreamingChatClient(api_key="your-key")
        >>> for event in client.stream("What is machine learning?"):
        ...     print(event)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        timeout: Optional[float] = 300.0,
        base_url: Optional[str] = None,
    ) -> None:
        resolved_key = api_key or os.getenv("CO_API_KEY") or os.getenv("COHERE_API_KEY")
        if not resolved_key:
            raise ValueError(
                "Cohere API key is required. Provide it via the api_key parameter, "
                "or set the CO_API_KEY or COHERE_API_KEY environment variable."
            )

        kwargs: Dict = {
            "api_key": resolved_key,
            "timeout": timeout,
        }
        if base_url:
            kwargs["base_url"] = base_url

        self._client = cohere.ClientV2(**kwargs)
        logger.info("Initialized StreamingChatClient (timeout=%s)", timeout)

    def stream(
        self,
        message: str,
        *,
        model: str = "command-a-03-2025",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None,
        stop_sequences: Optional[List[str]] = None,
    ) -> Iterator:
        """Stream a chat response from the Cohere API.

        Sends a chat request and returns an iterator of V2ChatStreamResponse
        events that can be consumed incrementally.

        Args:
            message: The user message to send.
            model: Cohere model name. Defaults to "command-a-03-2025".
            temperature: Sampling temperature (0.0-1.0).
            max_tokens: Maximum tokens to generate.
            system_prompt: Optional system message for the conversation.
            history: Previous conversation turns as list of
                {"role": "...", "content": "..."} dicts.
            stop_sequences: Sequences that stop generation.

        Returns:
            Iterator of V2ChatStreamResponse events from the Cohere API.

        Raises:
            cohere.errors.ApiError: If the API returns an error.
        """
        messages = _build_cohere_messages(
            message=message,
            system_prompt=system_prompt,
            history=history,
        )

        kwargs: Dict = {
            "model": model,
            "messages": messages,
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        if stop_sequences is not None:
            kwargs["stop_sequences"] = stop_sequences

        logger.info("Starting streaming chat (model=%s)", model)
        return self._client.chat_stream(**kwargs)

    def stream_from_request(self, request: ChatRequest) -> Iterator:
        """Stream a chat response from a ChatRequest configuration.

        Args:
            request: A ChatRequest with model, messages, and parameters.

        Returns:
            Iterator of V2ChatStreamResponse events.
        """
        last_user_message = ""
        history = []
        for msg in request.messages:
            if msg.get("role") == "user":
                last_user_message = msg.get("content", "")
            history.append(msg)

        # Remove the last user message from history since stream() adds it
        if history and history[-1].get("role") == "user":
            history = history[:-1]

        return self.stream(
            message=last_user_message,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            system_prompt=request.system_prompt,
            history=history if history else None,
            stop_sequences=request.stop_sequences,
        )


def _build_cohere_messages(
    message: str,
    system_prompt: Optional[str] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> List:
    """Build a Cohere ChatMessages list from simple message dicts.

    Converts plain dicts into the Cohere SDK's typed message objects
    (UserChatMessageV2, AssistantChatMessageV2, SystemChatMessageV2).

    Args:
        message: The current user message text.
        system_prompt: Optional system prompt to prepend.
        history: Previous conversation turns.

    Returns:
        List of Cohere message objects ready for the API.
    """
    messages = []

    if system_prompt:
        messages.append(
            cohere.SystemChatMessageV2(content=system_prompt)
        )

    if history:
        for turn in history:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            if role == "user":
                messages.append(cohere.UserChatMessageV2(content=content))
            elif role == "assistant":
                messages.append(cohere.AssistantChatMessageV2(content=content))
            elif role == "system":
                messages.append(cohere.SystemChatMessageV2(content=content))

    messages.append(cohere.UserChatMessageV2(content=message))

    return messages
