# Evidence API Endpoints

REST endpoints for evidence management operations.

## Main Endpoints

- `POST /api/v1/evidence/ingest` - Ingest document and extract evidence
- `GET /api/v1/evidence/{id}` - Get evidence details
- `GET /api/v1/evidence/search` - Search evidence
- `PUT /api/v1/evidence/{id}` - Update evidence metadata
- `DELETE /api/v1/evidence/{id}` - Archive/delete evidence
- `GET /api/v1/evidence/{id}/audit` - Get evidence audit trail

## Request/Response

Uses Pydantic schemas for validation and type safety.
