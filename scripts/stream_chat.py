#!/usr/bin/env python3
"""
Stream a chat response from Cohere in real time.

Sends a message to a Cohere model and prints the response tokens
as they arrive via Server-Sent Events.

Usage:
    python scripts/stream_chat.py "What is machine learning?"
    python scripts/stream_chat.py --model command-a-03-2025 --temperature 0.5 "Explain quantum computing"
    python scripts/stream_chat.py --system "You are a pirate." "Tell me about the ocean"
    python scripts/stream_chat.py --help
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
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "message",
        help="The message to send to the model",
    )
    parser.add_argument(
        "--model",
        default="command-a-03-2025",
        help="Cohere model name (default: command-a-03-2025)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Sampling temperature, 0.0-1.0 (default: model default, typically 0.3)",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Maximum tokens to generate (default: model maximum)",
    )
    parser.add_argument(
        "--system",
        default=None,
        help="System prompt to set the model's behavior",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Cohere API key (default: CO_API_KEY or COHERE_API_KEY env var)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=300.0,
        help="Request timeout in seconds (default: 300)",
    )
    parser.add_argument(
        "--show-usage",
        action="store_true",
        help="Display token usage statistics after completion",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    client = StreamingChatClient(
        api_key=args.api_key,
        timeout=args.timeout,
    )

    stream = client.stream(
        message=args.message,
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        system_prompt=args.system,
    )

    handler = StreamEventHandler(
        on_text=lambda text: print(text, end="", flush=True),
    )
    result = handler.consume(stream)

    # Print newline after streamed content
    print()

    if args.show_usage and result.usage:
        print(f"\n--- Usage ---")
        print(format_usage_stats(result.usage))
        print(f"Finish reason: {result.finish_reason}")
        if result.response_id:
            print(f"Response ID: {result.response_id}")


if __name__ == "__main__":
    main()
