"""Tests for StreamEventType enum values."""

from streaming_chat.events.event_types import StreamEventType


def test_all_event_types_have_string_values():
    """Every StreamEventType should have a lowercase hyphenated string value."""
    for member in StreamEventType:
        assert isinstance(member.value, str)
        assert "-" in member.value or member.value == "debug"


def test_content_delta_value():
    assert StreamEventType.CONTENT_DELTA == "content-delta"


def test_message_end_value():
    assert StreamEventType.MESSAGE_END == "message-end"
