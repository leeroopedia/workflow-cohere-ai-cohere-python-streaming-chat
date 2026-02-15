"""Tests for the formatting utility functions."""

from streaming_chat.utils.formatting import format_usage_stats


def test_format_with_billed_units():
    usage = {"billed_units": {"input_tokens": 10, "output_tokens": 50}}
    result = format_usage_stats(usage)
    assert "10 input" in result
    assert "50 output" in result


def test_format_with_full_usage():
    usage = {
        "billed_units": {"input_tokens": 10, "output_tokens": 50},
        "tokens": {"input_tokens": 12, "output_tokens": 55},
        "cached_tokens": 3,
    }
    result = format_usage_stats(usage)
    assert "Billed:" in result
    assert "Total:" in result
    assert "Cached:" in result


def test_format_none_usage():
    assert format_usage_stats(None) == "No usage data available"


def test_format_empty_usage():
    assert format_usage_stats({}) == "No usage data available"
