# Search Service Module

## Purpose

Provides hybrid search capabilities combining BM25 text search with vector similarity search. Acts as the primary search interface for document discovery.

## Responsibilities

1. **Hybrid Search**: Combine BM25 and vector similarity scoring
2. **Metadata Search**: Filter by case name, judge, section
3. **Result Ranking**: Rank and paginate search results
4. **Caching**: Cache search results in Redis for performance

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/search` | Hybrid search |
| POST | `/search/similarity` | Pure vector similarity |
| GET | `/search/case/{case_name}` | Search by case name |
| GET | `/search/judge/{judge}` | Search by judge |
| GET | `/search/section/{section}` | Search by section |

### Request Models

```python
class SearchRequest(BaseModel):
    query: str
    vector: list[float] | None = None
    limit: int = 10
    page: int = 1
    ranking_strategy: str = "combined_score"
    filters: dict[str, Any] | None = None
```

### Response Models

```python
{
    "results": [
        {
            "id": str,
            "score": float,
            "payload": {
                "document_id": str,
                "chunk_text": str,
                "case_name": str,
                "judge": str,
                "section": str,
                "page": int
            }
        }
    ],
    "pagination": {
        "page": int,
        "page_size": int,
        "total": int,
        "total_pages": int,
        "has_next": bool,
        "has_prev": bool
    }
}
```

## Internal Services

### Core Modules

| File | Purpose |
|------|---------|
| `hybrid_search.py` | BM25 + vector search implementation |
| `bm25_search.py` | BM25 text search |
| `metadata_search.py` | Metadata-based filtering |
| `ranking.py` | Result ranking and pagination |
| `caching.py` | Redis caching layer |

## Dependencies

```mermaid
graph LR
    SEARCH --> QDRANT
    SEARCH --> REDIS
```

| Service | Purpose |
|---------|---------|
| Qdrant | Vector database for similarity search |
| Redis | Search result caching |

## Configuration

```python
class Settings:
    service: ServiceConfig
    qdrant: QdrantConfig          # url, collection_name
    search: SearchConfig          # default_limit, max_limit, weights
    redis_url: str
```

### Search Config

| Setting | Default | Description |
|---------|---------|-------------|
| `default_limit` | 10 | Default results per page |
| `max_limit` | 100 | Maximum allowed limit |
| `bm25_weight` | 0.3 | BM25 scoring weight |
| `vector_weight` | 0.7 | Vector similarity weight |
| `cache_ttl` | 300 | Cache time-to-live in seconds |

### Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `QDRANT_URL` | No | `http://localhost:6333` |
| `REDIS_URL` | No | `redis://localhost:6379` |

## Common Workflows

### Hybrid Search Flow

```mermaid
flowchart TD
    A[POST /search] --> B{Check Cache}
    B -->|Cache Hit| C[Return Cached Results]
    B -->|Cache Miss| D[BM25 Search]
    D --> E[Vector Search]
    E --> F[Combine Scores]
    F --> G[Rank Results]
    G --> H[Cache Results]
    H --> I[Return Paginated]
```

## Known Limitations

1. **BM25 Implementation**: May require Qdrant's BM25 feature or custom implementation
2. **No Faceted Search**: No aggregation of search facets
3. **No Search Suggestions**: No auto-complete or suggestions

## Future Improvements

1. Add faceted search support
2. Implement search result highlighting
3. Add query expansion/rewriting
4. Implement search analytics