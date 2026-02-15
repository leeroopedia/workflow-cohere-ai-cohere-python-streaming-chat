#!/usr/bin/env python3
"""
Example: Simple text-only iteration without full event handling.

Uses iter_text() for the simplest possible streaming interface
when you only need the text content.

    export CO_API_KEY="your-cohere-api-key"
    python examples/iter_text_only.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from streaming_chat import StreamingChatClient, StreamEventHandler


def main() -> None:
    client = StreamingChatClient()
    handler = StreamEventHandler()

    stream = client.stream(
        message="Write a haiku about programming.",
        model="command-a-03-2025",
    )

    # iter_text yields only the text deltas -- no metadata, no event objects
    for text_chunk in handler.iter_text(stream):
        print(text_chunk, end="", flush=True)

    print()


if __name__ == "__main__":
    main()
