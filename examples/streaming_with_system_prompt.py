#!/usr/bin/env python3
"""
Example: Streaming chat with a system prompt for persona customization.

Demonstrates how to use a system prompt to control the model's
tone, expertise, and response style during streaming.

    export CO_API_KEY="your-cohere-api-key"
    python examples/streaming_with_system_prompt.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from streaming_chat import StreamingChatClient, StreamEventHandler


def main() -> None:
    client = StreamingChatClient()

    # Use a system prompt to shape the model's behavior
    stream = client.stream(
        message="What are the best practices for error handling in Python?",
        model="command-a-03-2025",
        system_prompt=(
            "You are a senior Python developer who gives concise, practical advice. "
            "Use code examples when helpful. Keep responses under 200 words."
        ),
    )

    handler = StreamEventHandler(
        on_text=lambda text: print(text, end="", flush=True),
    )
    result = handler.consume(stream)
    print()

    print(f"\nFinish reason: {result.finish_reason}")


if __name__ == "__main__":
    main()
