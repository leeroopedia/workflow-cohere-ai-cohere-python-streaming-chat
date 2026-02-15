#!/usr/bin/env python3
"""
Interactive multi-turn streaming chat with a Cohere model.

Starts an interactive session where each response is streamed
in real time. Conversation history is maintained across turns.

Usage:
    python scripts/multi_turn_chat.py
    python scripts/multi_turn_chat.py --model command-a-03-2025 --system "You are a helpful tutor."
    python scripts/multi_turn_chat.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from streaming_chat.client import StreamingChatClient
from streaming_chat.events import StreamEventHandler
from streaming_chat.utils.formatting import format_usage_stats

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--model",
        default="command-a-03-2025",
        help="Cohere model name (default: command-a-03-2025)",
    )
    parser.add_argument(
        "--system",
        default=None,
        help="System prompt to set the model's behavior",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Sampling temperature, 0.0-1.0",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Cohere API key (default: CO_API_KEY or COHERE_API_KEY env var)",
    )
    parser.add_argument(
        "--show-usage",
        action="store_true",
        help="Display token usage after each response",
    )
    args = parser.parse_args()

    client = StreamingChatClient(api_key=args.api_key)
    history = []

    print("Cohere Streaming Chat (type 'quit' or 'exit' to end)\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Goodbye!")
            break

        stream = client.stream(
            message=user_input,
            model=args.model,
            temperature=args.temperature,
            system_prompt=args.system,
            history=history if history else None,
        )

        print("Assistant: ", end="", flush=True)
        handler = StreamEventHandler(
            on_text=lambda text: print(text, end="", flush=True),
        )
        result = handler.consume(stream)
        print()

        if args.show_usage and result.usage:
            print(f"  [{format_usage_stats(result.usage)}]")

        # Update conversation history
        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": result.text})

        print()


if __name__ == "__main__":
    main()
