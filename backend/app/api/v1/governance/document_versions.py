"""Document Version API endpoints."""
import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import db_manager
from app.repositories.document_registry import DocumentVersionRepository, DocumentRepository
from app.repositories.base import NotFoundError, IntegrityError
from app.services.governance import DocumentVersionService, VersionServiceError, DuplicateChecksumError
from app.schemas.governance import (
    DocumentVersionCreateRequest, DocumentVersionResponse, DocumentVersionListResponse,
    PaginatedResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents/{document_id}/versions", tags=["versions"])

async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()

    async with SessionLocal() as session:
        yield session

async def get_version_service(session: AsyncSession = Depends(get_db_session)) -> DocumentVersionService:
    version_repo = DocumentVersionRepository(session)
    doc_repo = DocumentRepository(session)
    return DocumentVersionService(version_repo, doc_repo)

@router.post("", response_model=DocumentVersionResponse, status_code=201, summary="Upload version")
async def create_version(
    document_id: UUID,
    request: DocumentVersionCreateRequest,
    service: DocumentVersionService = Depends(get_version_service),
) -> DocumentVersionResponse:
    """Upload new document version."""
    try:
        version = await service.create_version(
            document_id=document_id,
            original_filename=request.original_filename,
            storage_filename=request.storage_filename,
            blob_location=request.blob_location,
            mime_type=request.mime_type,
            file_size=request.file_size,
            sha256_checksum=request.sha256_checksum,
            uploaded_by="api_user",
        )
        logger.info(f"Version uploaded: {document_id}")
        return DocumentVersionResponse.model_validate(version)
    except NotFoundError:
        logger.info(f"Document not found: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")
    except DuplicateChecksumError as e:
        logger.warning(f"Duplicate checksum: {str(e)}")
        raise HTTPException(status_code=409, detail=str(e))
    except VersionServiceError as e:
        logger.warning(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error uploading version: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("", response_model=PaginatedResponse[DocumentVersionListResponse], summary="List versions")
async def list_versions(
    document_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: DocumentVersionService = Depends(get_version_service),
) -> PaginatedResponse[DocumentVersionListResponse]:
    """List document versions."""
    try:
        versions, total = await service.get_versions(document_id, skip=skip, limit=limit)
        return PaginatedResponse[DocumentVersionListResponse](
            items=[DocumentVersionListResponse.model_validate(v) for v in versions],
            total=total, skip=skip, limit=limit, has_more=skip + limit < total,
        )
    except NotFoundError:
        logger.info(f"Document not found: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error listing versions: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/current", response_model=DocumentVersionResponse, summary="Get current version")
async def get_current_version(
    document_id: UUID,
    service: DocumentVersionService = Depends(get_version_service),
) -> DocumentVersionResponse:
    """Get active version for document."""
    try:
        version = await service.get_current_version(document_id)
        if not version:
            raise HTTPException(status_code=404, detail="No current version found")
        return DocumentVersionResponse.model_validate(version)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving current version: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
