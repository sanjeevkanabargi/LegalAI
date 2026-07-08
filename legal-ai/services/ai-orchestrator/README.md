# AI Orchestrator Service

The AI Orchestrator is the "brain" of LegalAI - it handles all AI-powered conversations and question answering.

## What does this service do?

When you ask a question in the chat, this service:
1. **Remembers the conversation** - Stores chat history in Redis
2. **Finds relevant documents** - Gets context from the Search Service
3. **Calls AI models** - Uses Gemini or Ollama to answer
4. **Creates citations** - Shows exactly where the answer came from
5. **Streams responses** - Sends answers in real-time as they're generated

## Quick Start

```bash
# Navigate to the service
cd services/ai-orchestrator

# Install Python dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload --port 8002

# Test it's working
curl http://localhost:8002/health
# Should return: {"status": "ok", "service": "ai-orchestrator"}
```

## API Endpoints

| Endpoint | Method | What it does |
|----------|--------|--------------|
| `/health` | GET | Check if service is running |
| `/chat` | POST | Send a question and get an AI response |
| `/chat/stream` | POST | Stream responses in real-time |

### Chat Example

```bash
# Ask a question
curl -X POST http://localhost:8002/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the contract termination clause?"}'

# Response:
# {
#   "response": "The termination clause states...",
#   "citations": [{"source": "Contract_A.pdf", "page": 5}]
# }
```

## Key Features Explained

### Conversation Memory
- **Why it matters:** So the AI remembers what you talked about earlier
- **Where it's stored:** Redis (a fast database)
- **Location:** `app/core/conversation_memory.py`

### Prompt Builder
- **Why it matters:** Formats your question with relevant context
- **Where it's stored:** `app/core/prompt_builder.py`
- **How it works:** Combines your question + document snippets + instructions

### Retriever
- **Why it matters:** Finds the most relevant parts of documents
- **Where it's stored:** `app/core/retriever.py`
- **How it works:** Calls Search Service with your question

### Citation Generator
- **Why it matters:** Shows lawyers where answers came from
- **Where it's stored:** `app/core/citation.py`
- **What it returns:** Document names, page numbers, section references

### Guardrails
- **Why it matters:** Prevents harmful or incorrect answers
- **Where it's stored:** `app/core/guardrails.py`
- **What it does:** Checks responses for safety before sending

## Project Structure

```
services/ai-orchestrator/
├── app/
│   ├── main.py              # Entry point - all routes
│   ├── core/
│   │   ├── __init__.py
│   │   ├── conversation_memory.py  # Chat history
│   │   ├── prompt_builder.py       # Build prompts for AI
│   │   ├── retriever.py            # Get document context
│   │   ├── citation.py             # Create citations
│   │   ├── hallucination.py        # Fact checking
│   │   ├── guardrails.py           # Safety checks
│   │   ├── summarizer.py           # Summarize long chats
│   │   ├── context.py              # Token management
│   │   └── llm_providers.py        # AI model connections
│   └── config/
│       └── settings.py       # Configuration
├── tests/
│   └── test_orchestrator.py  # Tests
└── README.md
```

## Environment Variables

```bash
# Required - AI API keys
GEMINI_API_KEY=your_gemini_api_key_here
OLLAMA_URL=http://localhost:11434

# Optional - Redis for conversation history
REDIS_URL=redis://localhost:6379
```

## For Junior Developers

**Quick tips:**
- All routes are in `app/main.py`
- Core logic is in `app/core/` files
- Each file has one main responsibility
- Run tests: `pytest tests/`
- Check code style: `make lint`