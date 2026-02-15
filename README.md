# Cohere Streaming Chat

> Stream real-time chat responses from Cohere language models using Server-Sent Events for token-by-token delivery.

## Overview

### What is this?

A workflow for streaming chat completions from Cohere's language models. Instead of waiting for the entire response to be generated, this workflow delivers text incrementally as each token is produced — giving users immediate feedback and dramatically reducing perceived latency.

### Why use this?

When interacting with large language models, waiting for a complete response can take several seconds for long-form content. Streaming solves this by delivering tokens as they're generated, so users see the first words immediately. This is the same mechanism that powers the real-time text appearance in ChatGPT, Claude, and similar interfaces.

Without streaming, your application would need to wait for the full response before displaying anything — creating an unresponsive experience for users.

### When to use this?

Use this workflow when building any application that displays LLM responses to users in real time:

**Example use cases:**
- Interactive chat interfaces and chatbots
- CLI tools that display AI-generated text
- Content generation dashboards
- Real-time writing assistants
- Any application where response latency matters

---

## Quick Start

### Prerequisites

- Python 3.10+
- A Cohere API key ([get one here](https://dashboard.cohere.com/api-keys))

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-cohere-ai-cohere-python-streaming-chat.git
cd workflow-cohere-ai-cohere-python-streaming-chat
pip install -r requirements.txt
```

### Set your API key

```bash
export CO_API_KEY="your-cohere-api-key"
```

### Basic Usage

```bash
# Stream a single response
python scripts/stream_chat.py "What is machine learning?"

# With a system prompt and usage stats
python scripts/stream_chat.py --system "Explain like I'm 5" --show-usage "What is gravity?"

# Interactive multi-turn chat
python scripts/multi_turn_chat.py
```

---

## Project Structure

```
workflow-cohere-ai-cohere-python-streaming-chat/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default model and generation parameters
├── src/
│   └── streaming_chat/
│       ├── __init__.py
│       ├── client/
│       │   ├── __init__.py
│       │   └── streaming_client.py   # Client initialization and stream dispatch
│       ├── events/
│       │   ├── __init__.py
│       │   ├── event_types.py        # Enum of all SSE event types
│       │   └── event_handler.py      # Event consumption and text aggregation
│       └── utils/
│           ├── __init__.py
│           ├── messages.py           # Message list construction helpers
│           └── formatting.py         # Usage stats formatting
├── scripts/
│   ├── stream_chat.py               # Single-message streaming (CLI entry point)
│   └── multi_turn_chat.py           # Interactive multi-turn session
├── examples/
│   ├── basic_streaming.py           # Minimal streaming example
│   ├── streaming_with_system_prompt.py
│   ├── iter_text_only.py            # Simplest text-only iteration
│   └── multi_turn_conversation.py   # Programmatic multi-turn demo
└── tests/
    ├── __init__.py
    ├── test_event_handler.py         # Event aggregation tests
    ├── test_event_types.py           # Enum validation tests
    └── test_formatting.py            # Formatting utility tests
```

**Why this structure?** This is an API client / inference workflow, so the code is organized around the three main concerns: **client** (connection and request management), **events** (SSE event consumption and aggregation), and **utils** (message construction and formatting). Scripts provide CLI entry points, while examples show programmatic usage patterns.

---

## Configuration

Default parameters are in `config/default.yaml`. All values can be overridden via CLI arguments.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | Cohere model identifier | `command-a-03-2025` |
| `temperature` | Sampling randomness (0.0-1.0) | `0.3` |
| `max_tokens` | Maximum output tokens | Model maximum |
| `timeout` | Request timeout in seconds | `300` |
| `system_prompt` | System message for model behavior | None |
| `stop_sequences` | Strings that halt generation | `[]` |

### Environment Variables

| Variable | Description |
|----------|-------------|
| `CO_API_KEY` | Cohere API key (preferred) |
| `COHERE_API_KEY` | Cohere API key (fallback) |
| `CO_API_URL` | Override the Cohere API base URL |

---

## Detailed Usage

### Workflow Steps

This workflow follows five steps that mirror the Cohere SDK's streaming pipeline:

#### Step 1: Initialize the Client

```python
from streaming_chat import StreamingChatClient

client = StreamingChatClient(api_key="your-key", timeout=300)
```

The same `ClientV2` instance handles both streaming and non-streaming requests internally.

#### Step 2: Configure the Chat Request

```python
# All parameters from the non-streaming chat endpoint are supported
stream = client.stream(
    message="Your question here",
    model="command-a-03-2025",
    temperature=0.5,
    max_tokens=1000,
    system_prompt="You are a helpful assistant.",
)
```

#### Step 3: Call the Streaming Endpoint

The `stream()` method calls `V2Client.chat_stream()` which returns an `Iterator[V2ChatStreamResponse]`. Under the hood, the SDK sends the HTTP request and wraps the response in an SSE decoder.

#### Step 4: Consume Streaming Events

```python
from streaming_chat import StreamEventHandler

handler = StreamEventHandler(
    on_text=lambda text: print(text, end="", flush=True),
)
result = handler.consume(stream)
```

Events arrive as typed objects with a `type` field:
- `message-start` — Initial metadata
- `content-delta` — Incremental text (the main content)
- `content-end` — End of a content block
- `tool-call-start/delta/end` — Function calling events
- `citation-start/end` — RAG citation events
- `message-end` — Final metadata with usage stats

#### Step 5: Aggregate and Finalize

```python
print(result.text)            # Complete concatenated response
print(result.finish_reason)   # "COMPLETE" or "MAX_TOKENS"
print(result.usage)           # Token counts and billing info
```

### Simple Text-Only Iteration

If you only need the text content without metadata:

```python
for chunk in handler.iter_text(stream):
    print(chunk, end="", flush=True)
```

### Multi-Turn Conversations

Pass conversation history to maintain context:

```python
history = [
    {"role": "user", "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a programming language..."},
]

stream = client.stream(
    message="What are its main uses?",
    history=history,
)
```

### Advanced Options

```bash
# Full CLI options
python scripts/stream_chat.py --help

# Verbose debug logging
python scripts/stream_chat.py --verbose "Hello"

# Custom model and temperature
python scripts/stream_chat.py --model command-a-03-2025 --temperature 0.8 "Write a poem"

# Limit output length
python scripts/stream_chat.py --max-tokens 100 "Summarize quantum mechanics"
```

---

## Development

### Running Tests

```bash
pip install pytest
PYTHONPATH=src pytest tests/ -v
```

### Code Style

The project uses type hints throughout and follows standard Python conventions. Run type checking with:

```bash
pip install mypy
PYTHONPATH=src mypy src/
```

---

## References

- [Cohere Python SDK](https://github.com/cohere-ai/cohere-python) — Official SDK repository
- [Cohere Chat API Documentation](https://docs.cohere.com/v2/docs/chat-api) — API reference and guides
- [Cohere API v1 to v2 Migration Guide](https://docs.cohere.com/v2/docs/migrating-v1-to-v2) — Migration instructions
- [Server-Sent Events Specification](https://html.spec.whatwg.org/multipage/server-sent-events.html) — SSE protocol reference

---

## License

MIT
