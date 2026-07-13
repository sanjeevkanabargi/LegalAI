# Embedding Service Module

## Purpose

Converts text into vector embeddings using various providers (Google, Sentence Transformers, Ollama). Manages embedding storage in Qdrant vector database.

## Responsibilities

1. **Text Embedding**: Generate embeddings from text
2. **Batch Processing**: Efficient batch embedding generation
3. **Provider Management**: Support multiple embedding providers
4. **Vector Storage**: Store embeddings in Qdrant

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/embed` | Single text embedding |
| POST | `/embed/batch` | Batch embedding |
| GET | `/document/{doc_id}/chunks` | Get document chunks |
| POST | `/document/{doc_id}/embed` | Embed document chunks |

### Request/Response Models

```python
# Embed request
{
    "text": "string"
}

# Embed response
{
    "embedding": [0.1, 0.2, ...],  # list[float]
    "model": "string",
    "dimensions": int
}

# Batch embed request
{
    "texts": ["text1", "text2", ...],
    "model": "string"  # optional
}
```

## Internal Services

### Core Modules

| File | Purpose |
|------|---------|
| `providers.py` | Embedding provider implementations |
| `qdrant.py` | Qdrant client wrapper |
| `storage.py` | Embedding storage logic |

### Embedding Providers

| Provider | Model | Description |
|----------|-------|-------------|
| `google` | textembedding-gecko | Google Generative AI embeddings |
| `sentence-transformers` | all-MiniLM-L6-v2 | Local HuggingFace model |
| `ollama` | nomic-embed-text | Ollama-hosted embeddings |

## Dependencies

```mermaid
graph LR
    EMBED --> QDRANT
    EMBED --> REDIS
    EMBED --> GEMINI[Gemini API]
    EMBED --> OLLAMA[Ollama API]
```

| Service | Purpose |
|---------|---------|
| Qdrant | Vector storage |
| Redis | Caching layer |
| Gemini/Ollama APIs | Embedding providers |

## Configuration

```python
class Settings:
    service: ServiceConfig
    embedding: EmbeddingConfig
    qdrant: QdrantConfig
    redis_url: str
```

### Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `EMBEDDING_PROVIDER` | No | `sentence-transformers` |
| `GEMINI_API_KEY` | For Google embeddings | - |
| `OLLAMA_URL` | For Ollama embeddings | `http://localhost:11434` |
| `QDRANT_URL` | No | `http://localhost:6333` |

## Known Limitations

1. **Embedded spark module**: Currently imports from `spark.embedding.providers` (needs refactoring)
2. **No model caching**: Models loaded on each request (should cache)
3. **No embedding versioning**: Can't track which model created which embedding

## Future Improvements

1. Fix spark module import (see known technical debt)
2. Implement model caching
3. Add embedding versioning
4. Support custom embedding dimensions