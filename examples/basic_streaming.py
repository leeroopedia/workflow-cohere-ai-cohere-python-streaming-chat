#!/usr/bin/env python3
"""
Basic example: Stream a single chat response from Cohere.

This is the simplest way to use the streaming chat workflow.
Set CO_API_KEY before running:

    export CO_API_KEY="your-cohere-api-key"
    python examples/basic_streaming.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from streaming_chat import StreamingChatClient, StreamEventHandler


def main() -> None:
    # Step 1: Initialize the client
    client = StreamingChatClient()

    # Step 2 & 3: Configure and call the streaming endpoint
    stream = client.stream(
        message="Explain what streaming responses are and why they matter for LLMs, in 3 sentences.",
        model="command-a-03-2025",
        temperature=0.3,
    )

    # Step 4: Consume streaming events with a text callback
    handler = StreamEventHandler(
        on_text=lambda text: print(text, end="", flush=True),
    )

    # Step 5: Aggregate and finalize
    result = handler.consume(stream)
    print()  # Newline after streamed text

    # Display final metadata
    print(f"\nFinish reason: {result.finish_reason}")
    if result.usage:
        billed = result.usage.get("billed_units", {})
        print(
            f"Tokens - Input: {billed.get('input_tokens', '?')}, "
            f"Output: {billed.get('output_tokens', '?')}"
        )


if __name__ == "__main__":
    main()
