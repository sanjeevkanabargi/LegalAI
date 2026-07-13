# AI Orchestrator Module

## Purpose

The AI Orchestrator is the core AI service that powers the chat feature using a RAG (Retrieval-Augmented Generation) pipeline. It coordinates between embedding and search services to retrieve relevant document context and generates responses using LLM providers.

## Responsibilities

1. **RAG Pipeline Management**: Orchestrates the full retrieval-augmented generation workflow
2. **Context Building**: Builds optimized context windows from conversation history and retrieved chunks
3. **LLM Routing**: Routes requests to appropriate LLM providers (Gemini primary, Ollama fallback)
4. **Guardrails**: Applies content filtering and validates responses
5. **Hallucination Detection**: Identifies when responses may not be grounded in source documents
6. **Citation Generation**: Creates citations linking responses to source documents

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/chat` | Non-streaming chat endpoint |
| POST | `/chat/stream` | Streaming chat endpoint |

### Request/Response Models

```python
class ChatRequest(BaseModel):
    query: str
    conversation_id: str | None = None
    provider: str | None = None  # "gemini", "ollama", or None for default

# Response structure
{
    "response": "string",
    "citations": [{"document_id": str, "page": int, "text": str}],
    "hallucination_check": {"detected": bool, "confidence": float},
    "guardrails_applied": ["list", "of", "rules"]
}
```

## Internal Services

### Core Modules

| File | Purpose |
|------|---------|
| `llm_providers.py` | Gemini and Ollama LLM integration |
| `retriever.py` | Context retrieval from embedding/search services |
| `context.py` | Context window building with conversation history |
| `prompt_builder.py` | Prompt construction for LLM |
| `citation.py` | Citation generation from source chunks |
| `guardrails.py` | Content filtering and validation |
| `hallucination.py` | Hallucination detection logic |

### Conversation Memory

Uses Redis to store conversation history with the following structure:
- Key: `conversation:{conversation_id}`
- TTL: Configurable (default: 24 hours)

## Dependencies

```mermaid
graph LR
    AI[AI Orchestrator] --> EMBED[Embedding Service]
    AI --> SEARCH[Search Service]
    AI --> REDIS[Redis]
    AI --> GEMINI[Gemini API]
    AI --> OLLAMA[Ollama API]
```

### Service Dependencies

| Service | Purpose |
|---------|---------|
| Embedding Service (8004) | Generate query embeddings for retrieval |
| Search Service (8003) | Vector similarity search for context |
| Redis | Conversation history storage |
| Gemini API | Primary LLM provider |
| Ollama | Fallback LLM provider |

## Configuration

```python
class Settings:
    service: ServiceConfig          # name, version, host, port
    llm: LLMConfig                # default_provider, max_context_tokens, temperature
    gemini: GeminiConfig          # api_key, model
    ollama: OllamaConfig        # url, model
    redis_url: str                # Redis connection URL
```

### Environment Variables

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `GEMINI_API_KEY` | Yes | - | Google Generative AI API key |
| `OLLAMA_URL` | No | `http://localhost:11434` | Ollama server URL |
| `REDIS_URL` | No | `redis://localhost:6379` | Redis connection URL |

## Common Workflows

### Chat Request Flow

```mermaid
sequenceDiagram
    participant CLIENT
    participant AI
    participant EMBED
    participant SEARCH
    participant LLM

    CLIENT->>AI: POST /chat {"query": "..."}
    AI->>EMBED: POST /embed {"text": query}
    EMBED-->>AI: {"embedding": [...]}
    AI->>SEARCH: POST /search {"vector": embedding}
    SEARCH-->>AI: {"results": [...]}
    AI->>AI: Build context window
    AI->>LLM: Generate response
    LLM-->>AI: Response text
    AI->>AI: Apply guardrails
    AI->>AI: Generate citations
    AI-->>CLIENT: Response with citations
```

### Streaming Chat Flow

Same as above, but uses `/chat/stream` endpoint for Server-Sent Events (SSE) streaming.

## Important Classes

### `ChatRequest` (main.py)
Request model for chat endpoints. Contains query, optional conversation_id, and optional provider override.

### `ContextManager` (core/context.py)
Builds context windows by combining conversation history with retrieved chunks, respecting token limits.

### `ConversationMemory` (core/conversation_memory.py)
Manages Redis-based conversation history storage and retrieval.

## Known Limitations

1. **No API Key Rotation**: Gemini and Ollama API keys are loaded once at startup
2. **No Rate Limit Protection**: LLM rate limiting is basic (100ms sleep between Gemini batches)
3. **No Circuit Breaker**: Failed LLM calls retry but don't circuit break
4. **Single Conversation Context**: Large conversations may exceed context window limits

## Future Improvements

1. Add Claude/OpenAI provider support (infrastructure exists)
2. Implement context summarization for long conversations
3. Add conversation history export feature
4. Implement streaming response guardrails