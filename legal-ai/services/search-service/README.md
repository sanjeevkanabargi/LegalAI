# Search Service

Finds relevant legal documents using hybrid search (text matching + semantic similarity).

## What is hybrid search?

Hybrid search combines two methods:
1. **BM25 (text search)** - Finds documents with matching keywords
2. **Vector search (semantic)** - Finds documents with similar meaning

For example, searching "contract termination":
- BM25 finds documents with those exact words
- Vector search finds documents discussing "agreement cancellation" or "contract ending"

## What does this service do?

1. **Receives search queries** - From the frontend or AI orchestrator
2. **Runs hybrid search** - Combines BM25 and vector search
3. **Ranks results** - Orders by relevance score
4. **Caches results** - Saves recent searches in Redis
5. **Returns paginated results** - Handles large result sets

## Quick Start

```bash
# Navigate to the service
cd services/search-service

# Install Python dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload --port 8003

# Test it's working
curl http://localhost:8003/health
# Should return: {"status": "ok", "service": "search-service"}
```

## API Endpoints

| Endpoint | Method | What it does |
|----------|--------|--------------|
| `/health` | GET | Check if service is running |
| `/search` | POST | Hybrid search with query |
| `/search/similarity` | POST | Vector-only similarity search |
| `/search/case/{name}` | GET | Search by case name |
| `/search/judge/{name}` | GET | Search by judge name |
| `/search/section/{name}` | GET | Search by section |

### Search Example

```bash
# Search for documents
curl -X POST http://localhost:8003/search \
  -H "Content-Type: application/json" \
  -d '{"query": "contract termination", "limit": 10}'

# Response:
# {
#   "results": [
#     {"document_id": "contract_123", "score": 0.95, "text": "Termination clause..."}
#   ],
#   "pagination": {"page": 1, "has_next": false}
# }
```

## Search Types Explained

### Hybrid Search (30% BM25 + 70% Vector)
- Best for general queries
- Combines keyword and semantic matching

### BM25 Search
- Traditional keyword search
- Good for exact term matching

### Vector Search
- Semantic similarity
- Understands meaning, not just words

### Metadata Search
- Search by case name, judge, or section
- Fast filtering on known attributes

## Project Structure

```
services/search-service/
├── app/
│   ├── main.py              # Entry point - all routes
│   ├── core/
│   │   ├── hybrid_search.py    # Combined BM25 + vector
│   │   ├── bm25.py             # Keyword search
│   │   ├── vector_search.py    # Semantic search
│   │   ├── metadata_search.py  # Case/judge/section search
│   │   ├── ranking.py            # Order results
│   │   ├── caching.py            # Redis cache
│   │   └── __init__.py
│   └── config/
│       └── settings.py      # Configuration
├── tests/
│   └── test_search.py       # Tests
└── README.md
```

## Environment Variables

```bash
# Qdrant vector database
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=document_embeddings

# Redis for caching
REDIS_URL=redis://localhost:6379
SEARCH_CACHE_TTL=300  # 5 minutes
```

## For Junior Developers

**Quick tips:**
- Routes are in `app/main.py`
- Core logic is in `app/core/` files
- BM25 uses `rank_bm25` library
- Vector search uses `qdrant-client`
- Caching uses Redis
- Each search type is in its own file