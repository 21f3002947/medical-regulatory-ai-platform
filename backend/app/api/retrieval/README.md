# Retrieval API Endpoints

REST endpoints for evidence retrieval operations.

## Main Endpoints

- `POST /api/v1/retrieval/search` - Search for evidence
- `POST /api/v1/retrieval/rank` - Rank evidence by relevance
- `GET /api/v1/retrieval/{query_id}/results` - Get search results
- `GET /api/v1/retrieval/{query_id}/trace` - Get search execution trace

## Features

- Vector similarity search
- Semantic ranking
- Explanation generation
- Trace information
