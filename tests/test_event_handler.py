"""Tests for the StreamEventHandler event consumption and aggregation."""

from unittest.mock import MagicMock

from streaming_chat.events.event_handler import StreamEventHandler, StreamResult
from streaming_chat.events.event_types import StreamEventType


def _make_event(event_type: str, **kwargs):
    """Create a mock event with a type attribute and nested delta."""
    event = MagicMock()
    event.type = event_type
    for key, value in kwargs.items():
        setattr(event, key, value)
    return event


def _make_content_delta(text: str):
    """Create a mock content-delta event with nested text."""
    event = MagicMock()
    event.type = StreamEventType.CONTENT_DELTA
    event.delta.message.content.text = text
    return event


def _make_message_end(finish_reason="COMPLETE"):
    """Create a mock message-end event."""
    event = MagicMock()
    event.type = StreamEventType.MESSAGE_END
    event.id = "resp-123"
    event.delta.finish_reason = finish_reason
    event.delta.usage.billed_units.input_tokens = 10
    event.delta.usage.billed_units.output_tokens = 25
    event.delta.usage.tokens.input_tokens = 10
    event.delta.usage.tokens.output_tokens = 25
    event.delta.usage.cached_tokens = None
    return event


def test_consume_aggregates_text():
    """StreamEventHandler.consume should concatenate content-delta text."""
    events = [
        _make_content_delta("Hello"),
        _make_content_delta(", "),
        _make_content_delta("world!"),
        _make_message_end(),
    ]

    handler = StreamEventHandler()
    result = handler.consume(iter(events))

    assert result.text == "Hello, world!"
    assert result.finish_reason == "COMPLETE"


def test_consume_calls_on_text_callback():
    """on_text callback should be called for each content delta."""
    events = [
        _make_content_delta("A"),
        _make_content_delta("B"),
        _make_message_end(),
    ]

    collected = []
    handler = StreamEventHandler(on_text=lambda t: collected.append(t))
    handler.consume(iter(events))

    assert collected == ["A", "B"]


def test_consume_empty_stream():
    """An empty stream should return an empty StreamResult."""
    handler = StreamEventHandler()
    result = handler.consume(iter([]))

    assert result.text == ""
    assert result.finish_reason is None
    assert result.usage is None


def test_iter_text_yields_deltas():
    """iter_text should yield only text strings."""
    events = [
        _make_content_delta("foo"),
        _make_content_delta("bar"),
        _make_message_end(),
    ]

    handler = StreamEventHandler()
    texts = list(handler.iter_text(iter(events)))

    assert texts == ["foo", "bar"]


def test_message_start_captures_id():
    """message-start event should set the response_id."""
    start_event = MagicMock()
    start_event.type = StreamEventType.MESSAGE_START
    start_event.id = "resp-456"

    handler = StreamEventHandler()
    result = handler.consume(iter([start_event]))

    assert result.response_id == "resp-456"
