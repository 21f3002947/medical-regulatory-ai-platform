"""
Governance API Router.

This package exposes the Document Governance domain services through REST APIs.

Modules:
- documents: Document registration, lifecycle, metadata
- document_versions: Document version management and upload
- templates: Regulatory template management
- template_sections: Template section hierarchy management
"""

from fastapi import APIRouter

# Import routers from submodules
from app.api.v1.governance.documents import router as documents_router
from app.api.v1.governance.document_versions import router as versions_router
from app.api.v1.governance.templates import router as templates_router
from app.api.v1.governance.template_sections import router as sections_router

# Create combined router
router = APIRouter(prefix="/governance", tags=["governance"])

# Include all sub-routers
router.include_router(documents_router)
router.include_router(versions_router)
router.include_router(templates_router)
router.include_router(sections_router)

__all__ = ["router"]
