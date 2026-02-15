"""
Enumeration of Cohere V2 streaming chat event types.

Maps the discriminated union types from V2ChatStreamResponse to a clean
enum for event filtering and dispatch.
"""

from enum import Enum


class StreamEventType(str, Enum):
    """Event types emitted during a Cohere streaming chat response.

    Each event type corresponds to a specific phase of the streaming
    response lifecycle:

    - MESSAGE_START: Initial event with response metadata
    - CONTENT_START: Signals the beginning of a content block
    - CONTENT_DELTA: Incremental text chunk
    - CONTENT_END: Signals the end of a content block
    - TOOL_PLAN_DELTA: Incremental tool planning text
    - TOOL_CALL_START: Beginning of a tool call
    - TOOL_CALL_DELTA: Incremental tool call arguments
    - TOOL_CALL_END: End of a tool call
    - CITATION_START: Beginning of a citation reference
    - CITATION_END: End of a citation reference
    - MESSAGE_END: Final event with usage stats and finish reason
    - DEBUG: Debug information (e.g., rendered prompt)
    """

    MESSAGE_START = "message-start"
    CONTENT_START = "content-start"
    CONTENT_DELTA = "content-delta"
    CONTENT_END = "content-end"
    TOOL_PLAN_DELTA = "tool-plan-delta"
    TOOL_CALL_START = "tool-call-start"
    TOOL_CALL_DELTA = "tool-call-delta"
    TOOL_CALL_END = "tool-call-end"
    CITATION_START = "citation-start"
    CITATION_END = "citation-end"
    MESSAGE_END = "message-end"
    DEBUG = "debug"
