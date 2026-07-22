"""Document API endpoints - Document registration, lifecycle, and metadata management."""

import logging
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import db_manager, transaction, DatabaseTransactionError
from app.repositories.document_registry import DocumentRepository, DocumentVersionRepository, TemplateRepository
from app.repositories.base import NotFoundError, IntegrityError, DatabaseError
from app.services.governance import (
    DocumentService,
    DocumentVersionService,
    TemplateService,
    MetadataValidationService,
    DocumentServiceError,
    InvalidStateTransitionError,
)
from app.schemas.governance import (
    DocumentCreateRequest,
    DocumentUpdateRequest,
    DocumentTransitionRequest,
    DocumentTemplateAssociationRequest,
    DocumentResponse,
    DocumentListResponse,
    PaginatedResponse,
    ErrorResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()

    async with SessionLocal() as session:
        yield session


async def get_document_service(session: AsyncSession = Depends(get_db_session)) -> DocumentService:
    """Get DocumentService with dependencies."""
    doc_repo = DocumentRepository(session)
    version_repo = DocumentVersionRepository(session)
    template_repo = TemplateRepository(session)
    version_service = DocumentVersionService(version_repo, doc_repo)
    template_service = TemplateService(template_repo, None, MetadataValidationService(session))
    validation_service = MetadataValidationService(session)

    return DocumentService(
        doc_repo=doc_repo,
        version_repo=version_repo,
        template_repo=template_repo,
        version_service=version_service,
        template_service=template_service,
        validation_service=validation_service,
    )


@router.post("", response_model=DocumentResponse, status_code=201, summary="Register document")
async def register_document(
    request: DocumentCreateRequest,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Register new regulated document."""
    try:
        async with transaction(service.doc_repo.session):
            document = await service.register_document(
                document_number=request.document_number,
                title=request.title,
                template_id=request.template_id,
                document_type_id=request.document_type_id,
                submission_type_id=request.submission_type_id,
                regulatory_authority_id=request.regulatory_authority_id,
                created_by="api_user",
                description=request.description,
            )
            logger.info(f"Document registered: {document.document_number}")
            return DocumentResponse.model_validate(document)
    except DatabaseTransactionError as e:
        logger.error(f"Transaction failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database transaction failed")
    except IntegrityError as e:
        logger.warning(f"Document registration failed: {str(e)}")
        raise HTTPException(status_code=409, detail=str(e))
    except DocumentServiceError as e:
        logger.warning(f"Document registration failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("", response_model=PaginatedResponse[DocumentListResponse], summary="List documents")
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    document_type_id: Optional[UUID] = None,
    template_id: Optional[UUID] = None,
    processing_stage_id: Optional[UUID] = None,
    service: DocumentService = Depends(get_document_service),
) -> PaginatedResponse[DocumentListResponse]:
    """List documents with optional filtering."""
    try:
        documents, total = await service.get_documents(
            skip=skip,
            limit=limit,
            document_type_id=document_type_id,
            template_id=template_id,
            processing_stage_id=processing_stage_id,
        )
        return PaginatedResponse[DocumentListResponse](
            items=[DocumentListResponse.model_validate(doc) for doc in documents],
            total=total,
            skip=skip,
            limit=limit,
            has_more=skip + limit < total,
        )
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{document_id}", response_model=DocumentResponse, summary="Get document")
async def get_document(
    document_id: UUID,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Fetch document by ID."""
    try:
        document = await service.get_document(document_id)
        return DocumentResponse.model_validate(document)
    except NotFoundError:
        logger.info(f"Document not found: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error retrieving document: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{document_id}", response_model=DocumentResponse, summary="Update document")
async def update_document(
    document_id: UUID,
    request: DocumentUpdateRequest,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Update document metadata."""
    raise HTTPException(status_code=501, detail="Update not yet implemented")


@router.delete("/{document_id}", status_code=204, summary="Delete document")
async def delete_document(
    document_id: UUID,
    service: DocumentService = Depends(get_document_service),
) -> None:
    """Soft delete document."""
    try:
        await service.soft_delete(document_id, updated_by="api_user")
        logger.info(f"Document deleted: {document_id}")
    except NotFoundError:
        logger.info(f"Document not found for deletion: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{document_id}/transition", response_model=DocumentResponse, summary="Transition lifecycle")
async def transition_lifecycle(
    document_id: UUID,
    request: DocumentTransitionRequest,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Transition document to new processing stage."""
    try:
        document = await service.transition_lifecycle(
            document_id=document_id,
            new_stage_id=request.new_stage_id,
            updated_by="api_user",
        )
        logger.info(f"Document lifecycle transitioned: {document_id}")
        return DocumentResponse.model_validate(document)
    except NotFoundError:
        logger.info(f"Document not found for transition: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")
    except InvalidStateTransitionError as e:
        logger.warning(f"Invalid state transition: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except DocumentServiceError as e:
        logger.warning(f"Lifecycle transition failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error during lifecycle transition: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{document_id}/template", response_model=DocumentResponse, summary="Associate template")
async def associate_template(
    document_id: UUID,
    request: DocumentTemplateAssociationRequest,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Associate document with template."""
    try:
        document = await service.associate_template(
            document_id=document_id,
            template_id=request.template_id,
            updated_by="api_user",
        )
        logger.info(f"Template associated: {document_id}")
        return DocumentResponse.model_validate(document)
    except NotFoundError:
        logger.info(f"Document or template not found: {document_id}")
        raise HTTPException(status_code=404, detail="Document or template not found")
    except DocumentServiceError as e:
        logger.warning(f"Template association failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error associating template: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
