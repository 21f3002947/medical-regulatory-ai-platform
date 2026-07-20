# Review Workflow API Endpoints

REST endpoints for peer review operations.

## Main Endpoints

- `POST /api/v1/reviewer/reviews` - Create review request
- `GET /api/v1/reviewer/reviews/{id}` - Get review details
- `POST /api/v1/reviewer/reviews/{id}/submit` - Submit review comments
- `POST /api/v1/reviewer/reviews/{id}/approve` - Approve document
- `POST /api/v1/reviewer/reviews/{id}/reject` - Request revisions

## Features

- Review request management
- Comment tracking
- Approval workflows
- Status tracking
