"""
Stream event handler for consuming and aggregating Cohere SSE events.

Iterates over V2ChatStreamResponse events from chat_stream(), extracts
text deltas, and aggregates them into a complete response with metadata.
"""

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterator, List, Optional

from .event_types import StreamEventType

logger = logging.getLogger(__name__)


@dataclass
class StreamResult:
    """Aggregated result from a completed streaming response.

    Attributes:
        text: The full concatenated response text.
        finish_reason: Why generation stopped (e.g., "COMPLETE", "MAX_TOKENS").
        usage: Token usage statistics from the message-end event.
        response_id: Unique identifier for the response.
        tool_calls: List of tool call dicts if the model requested tool use.
    """

    text: str = ""
    finish_reason: Optional[str] = None
    usage: Optional[Dict[str, Any]] = None
    response_id: Optional[str] = None
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)


class StreamEventHandler:
    """Consumes Cohere streaming events and aggregates the response.

    Iterates over V2ChatStreamResponse events, dispatches to registered
    callbacks, accumulates text deltas, and produces a final StreamResult.

    Args:
        on_text: Callback invoked with each text delta string.
        on_event: Callback invoked with each raw event object.

    Example:
        >>> handler = StreamEventHandler(on_text=lambda t: print(t, end="", flush=True))
        >>> result = handler.consume(stream_iterator)
        >>> print(f"\\nDone: {result.finish_reason}")
    """

    def __init__(
        self,
        on_text: Optional[Callable[[str], None]] = None,
        on_event: Optional[Callable[[Any], None]] = None,
    ) -> None:
        self._on_text = on_text
        self._on_event = on_event

    def consume(self, stream: Iterator) -> StreamResult:
        """Consume all events from a stream and return the aggregated result.

        Args:
            stream: Iterator of V2ChatStreamResponse events from chat_stream().

        Returns:
            StreamResult with the full text, finish reason, and usage stats.
        """
        result = StreamResult()
        text_parts: List[str] = []
        current_tool_call: Optional[Dict[str, Any]] = None

        for event in stream:
            if self._on_event:
                self._on_event(event)

            event_type = getattr(event, "type", None)

            if event_type == StreamEventType.MESSAGE_START:
                result.response_id = getattr(event, "id", None)
                logger.debug("Stream started (id=%s)", result.response_id)

            elif event_type == StreamEventType.CONTENT_DELTA:
                delta = getattr(event, "delta", None)
                if delta is not None:
                    message = getattr(delta, "message", None)
                    if message is not None:
                        content = getattr(message, "content", None)
                        if content is not None:
                            text = getattr(content, "text", None)
                            if text:
                                text_parts.append(text)
                                if self._on_text:
                                    self._on_text(text)

            elif event_type == StreamEventType.TOOL_CALL_START:
                delta = getattr(event, "delta", None)
                if delta is not None:
                    message = getattr(delta, "message", None)
                    if message is not None:
                        tool_call = getattr(message, "tool_calls", None)
                        if tool_call:
                            current_tool_call = {
                                "id": getattr(tool_call, "id", None),
                                "type": getattr(tool_call, "type", "function"),
                                "function": {
                                    "name": getattr(
                                        getattr(tool_call, "function", None),
                                        "name",
                                        None,
                                    ),
                                    "arguments": "",
                                },
                            }

            elif event_type == StreamEventType.TOOL_CALL_DELTA:
                if current_tool_call is not None:
                    delta = getattr(event, "delta", None)
                    if delta is not None:
                        message = getattr(delta, "message", None)
                        if message is not None:
                            tool_call = getattr(message, "tool_calls", None)
                            if tool_call:
                                func = getattr(tool_call, "function", None)
                                if func:
                                    args = getattr(func, "arguments", "")
                                    if args:
                                        current_tool_call["function"]["arguments"] += args

            elif event_type == StreamEventType.TOOL_CALL_END:
                if current_tool_call is not None:
                    result.tool_calls.append(current_tool_call)
                    logger.debug(
                        "Tool call completed: %s",
                        current_tool_call["function"].get("name"),
                    )
                    current_tool_call = None

            elif event_type == StreamEventType.MESSAGE_END:
                result.response_id = getattr(event, "id", None) or result.response_id
                delta = getattr(event, "delta", None)
                if delta is not None:
                    result.finish_reason = getattr(delta, "finish_reason", None)
                    usage = getattr(delta, "usage", None)
                    if usage is not None:
                        result.usage = _extract_usage(usage)
                logger.info(
                    "Stream completed (finish_reason=%s)", result.finish_reason
                )

        result.text = "".join(text_parts)
        return result

    def iter_text(self, stream: Iterator) -> Iterator[str]:
        """Yield only the text deltas from a stream.

        A simpler interface when you only need the text content and
        don't need the full StreamResult.

        Args:
            stream: Iterator of V2ChatStreamResponse events.

        Yields:
            Text delta strings as they arrive.
        """
        for event in stream:
            event_type = getattr(event, "type", None)
            if event_type == StreamEventType.CONTENT_DELTA:
                delta = getattr(event, "delta", None)
                if delta is not None:
                    message = getattr(delta, "message", None)
                    if message is not None:
                        content = getattr(message, "content", None)
                        if content is not None:
                            text = getattr(content, "text", None)
                            if text:
                                yield text


def _extract_usage(usage: Any) -> Dict[str, Any]:
    """Extract usage statistics into a plain dict.

    Args:
        usage: A Cohere Usage object with billed_units and tokens.

    Returns:
        Dict with billed_units and tokens sub-dicts.
    """
    result: Dict[str, Any] = {}

    billed_units = getattr(usage, "billed_units", None)
    if billed_units is not None:
        result["billed_units"] = {
            "input_tokens": getattr(billed_units, "input_tokens", None),
            "output_tokens": getattr(billed_units, "output_tokens", None),
        }

    tokens = getattr(usage, "tokens", None)
    if tokens is not None:
        result["tokens"] = {
            "input_tokens": getattr(tokens, "input_tokens", None),
            "output_tokens": getattr(tokens, "output_tokens", None),
        }

    cached = getattr(usage, "cached_tokens", None)
    if cached is not None:
        result["cached_tokens"] = cached

    return result
