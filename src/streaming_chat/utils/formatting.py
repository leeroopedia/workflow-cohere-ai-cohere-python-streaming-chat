"""
Formatting utilities for streaming chat results.

Provides human-readable formatting of usage statistics and stream metadata.
"""

from typing import Any, Dict, Optional


def format_usage_stats(usage: Optional[Dict[str, Any]]) -> str:
    """Format usage statistics into a human-readable string.

    Args:
        usage: Usage dict from StreamResult.usage, or None.

    Returns:
        Formatted string with token counts and billing info.

    Example:
        >>> format_usage_stats({"billed_units": {"input_tokens": 10, "output_tokens": 50}})
        'Billed: 10 input / 50 output tokens'
    """
    if not usage:
        return "No usage data available"

    parts = []

    billed = usage.get("billed_units")
    if billed:
        input_t = billed.get("input_tokens", "?")
        output_t = billed.get("output_tokens", "?")
        parts.append(f"Billed: {input_t} input / {output_t} output tokens")

    tokens = usage.get("tokens")
    if tokens:
        input_t = tokens.get("input_tokens", "?")
        output_t = tokens.get("output_tokens", "?")
        parts.append(f"Total: {input_t} input / {output_t} output tokens")

    cached = usage.get("cached_tokens")
    if cached is not None:
        parts.append(f"Cached: {cached} tokens")

    return " | ".join(parts) if parts else "No usage data available"
