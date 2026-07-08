# Embedding Service

Converts legal document text into numerical vectors (embeddings) for semantic search.

## What are embeddings?

Think of embeddings as a way to turn words into numbers that capture meaning. For example:
- "Contract" and "Agreement" will have similar vector numbers
- This lets us find documents even when they don't have exact word matches

## What does this service do?

1. **Receives text** - From crawlers or document uploads
2. **Converts to vectors** - Using AI models
3. **Stores in Qdrant** - A vector database for fast search
4. **Handles batching** - Processes many documents at once

## Supported Models

| Provider | Model | When to use |
|----------|-------|-------------|
| Google | `gemini-embedding` | Best quality, paid |
| Local | `sentence-transformers/all-MiniLM-L6-v2` | Free, decent quality |
| Ollama | `nomic-embed-text` | Free, runs locally |

## Quick Start

```bash
# Navigate to the service
cd services/embedding-service

# Install Python dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload --port 8004

# Test it's working
curl http://localhost:8004/health
# Should return: {"status": "ok", "service": "embedding-service"}
```

## API Endpoints

| Endpoint | Method | What it does |
|----------|--------|--------------|
| `/health` | GET | Check if service is running |
| `/embed` | POST | Convert text to embeddings |
| `/models` | GET | List available models |

### Embed Example

```bash
# Convert text to vectors
curl -X POST http://localhost:8004/embed \
  -H "Content-Type: application/json" \
  -d '{"texts": ["contract termination clause", "agreement terms"], "provider": "ollama"}'

# Response:
# {
#   "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
#   "model": "nomic-embed-text",
#   "dimensions": 768
# }
```

## Project Structure

```
services/embedding-service/
├── app/
│   ├── main.py              # Entry point - all routes
│   ├── core/
│   │   └── providers.py     # AI model connections
│   ├── config/
│   │   └── settings.py      # Configuration
│   └── __init__.py
├── tests/
│   └── test_embedding.py    # Tests
└── README.md
```

## Environment Variables

```bash
# Choose your embedding provider
GEMINI_API_KEY=your_gemini_api_key_here
EMBEDDING_PROVIDER=gemini  # or: ollama, sentence_transformer

# Qdrant for vector storage
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=document_embeddings

# Ollama (if using)
OLLAMA_URL=http://localhost:11434
```

## For Junior Developers

**Quick tips:**
- All routes are in `app/main.py`
- Model connections are in `app/core/providers.py`
- Each provider has the same interface - easy to swap
- Run tests: `pytest tests/`
- Embeddings are just lists of numbers (vectors)
- Qdrant is like a database, but for vectors instead of rows