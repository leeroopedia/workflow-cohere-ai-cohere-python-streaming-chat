"""
Utilities for building Cohere chat message sequences.

Provides helpers to construct properly typed message lists from
various input formats (plain strings, dicts, conversation histories).
"""

from typing import Dict, List, Optional

import cohere


def build_messages(
    user_message: str,
    *,
    system_prompt: Optional[str] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> List:
    """Build a Cohere ChatMessages list from plain inputs.

    Converts simple strings and dicts into the Cohere SDK's typed message
    objects (UserChatMessageV2, AssistantChatMessageV2, SystemChatMessageV2).

    Args:
        user_message: The current user message text.
        system_prompt: Optional system prompt to prepend.
        history: Previous conversation turns as list of
            {"role": "user|assistant|system", "content": "..."} dicts.

    Returns:
        List of Cohere message objects ready for chat_stream().

    Example:
        >>> msgs = build_messages(
        ...     "What is Python?",
        ...     system_prompt="You are a helpful assistant.",
        ...     history=[{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}],
        ... )
    """
    messages = []

    if system_prompt:
        messages.append(cohere.SystemChatMessageV2(content=system_prompt))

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

    messages.append(cohere.UserChatMessageV2(content=user_message))

    return messages
