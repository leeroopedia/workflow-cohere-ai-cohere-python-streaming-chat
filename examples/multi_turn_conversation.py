#!/usr/bin/env python3
"""
Example: Multi-turn conversation with streaming responses.

Shows how to maintain conversation history across multiple
streaming exchanges with the model.

    export CO_API_KEY="your-cohere-api-key"
    python examples/multi_turn_conversation.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from streaming_chat import StreamingChatClient, StreamEventHandler


def stream_and_print(client: StreamingChatClient, message: str, history=None, system_prompt=None):
    """Helper that streams a message and returns the result."""
    stream = client.stream(
        message=message,
        model="command-a-03-2025",
        system_prompt=system_prompt,
        history=history,
    )
    handler = StreamEventHandler(
        on_text=lambda t: print(t, end="", flush=True),
    )
    result = handler.consume(stream)
    print("\n")
    return result


def main() -> None:
    client = StreamingChatClient()
    history = []

    # Turn 1
    print("User: What is the capital of France?\n")
    print("Assistant: ", end="")
    result = stream_and_print(client, "What is the capital of France?")
    history.append({"role": "user", "content": "What is the capital of France?"})
    history.append({"role": "assistant", "content": result.text})

    # Turn 2 - references previous context
    print("User: What is its population?\n")
    print("Assistant: ", end="")
    result = stream_and_print(
        client,
        "What is its population?",
        history=history,
    )
    history.append({"role": "user", "content": "What is its population?"})
    history.append({"role": "assistant", "content": result.text})

    # Turn 3
    print("User: Name three famous landmarks there.\n")
    print("Assistant: ", end="")
    result = stream_and_print(
        client,
        "Name three famous landmarks there.",
        history=history,
    )


if __name__ == "__main__":
    main()
