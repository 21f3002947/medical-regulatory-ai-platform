"""Template API endpoints."""
import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import db_manager
from app.repositories.document_registry import TemplateRepository, TemplateSectionRepository
from app.repositories.base import NotFoundError, IntegrityError
from app.services.governance import TemplateService, MetadataValidationService, TemplateServiceError
from app.schemas.governance import (
    TemplateCreateRequest, TemplateUpdateRequest, TemplateResponse, TemplateListResponse,
    PaginatedResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/templates", tags=["templates"])

async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()

    async with SessionLocal() as session:
        yield session

async def get_template_service(session: AsyncSession = Depends(get_db_session)) -> TemplateService:
    template_repo = TemplateRepository(session)
    section_repo = TemplateSectionRepository(session)
    validation_service = MetadataValidationService(session)
    return TemplateService(template_repo, section_repo, validation_service)

@router.post("", response_model=TemplateResponse, status_code=201, summary="Register template")
async def register_template(
    request: TemplateCreateRequest,
    service: TemplateService = Depends(get_template_service),
) -> TemplateResponse:
    """Register new regulatory template."""
    try:
        template = await service.register_template(
            template_name=request.template_name,
            template_version=request.template_version,
            template_type_id=request.template_type_id,
            regulatory_authority_id=request.regulatory_authority_id,
            description=request.description,
        )
        logger.info(f"Template registered: {template.template_name}")
        return TemplateResponse.model_validate(template)
    except IntegrityError as e:
        logger.warning(f"Template registration failed: {str(e)}")
        raise HTTPException(status_code=409, detail=str(e))
    except TemplateServiceError as e:
        logger.warning(f"Template registration failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error registering template: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("", response_model=PaginatedResponse[TemplateListResponse], summary="List templates")
async def list_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: TemplateService = Depends(get_template_service),
) -> PaginatedResponse[TemplateListResponse]:
    """List templates."""
    try:
        templates, total = await service.get_templates(skip=skip, limit=limit)
        return PaginatedResponse[TemplateListResponse](
            items=[TemplateListResponse.model_validate(t) for t in templates],
            total=total, skip=skip, limit=limit, has_more=skip + limit < total,
        )
    except Exception as e:
        logger.error(f"Error listing templates: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{template_id}", response_model=TemplateResponse, summary="Get template")
async def get_template(
    template_id: UUID,
    service: TemplateService = Depends(get_template_service),
) -> TemplateResponse:
    """Get template by ID."""
    try:
        template = await service.get_template(template_id)
        return TemplateResponse.model_validate(template)
    except NotFoundError:
        logger.info(f"Template not found: {template_id}")
        raise HTTPException(status_code=404, detail="Template not found")
    except Exception as e:
        logger.error(f"Error retrieving template: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/{template_id}", response_model=TemplateResponse, summary="Update template")
async def update_template(
    template_id: UUID,
    request: TemplateUpdateRequest,
    service: TemplateService = Depends(get_template_service),
) -> TemplateResponse:
    """Update template metadata."""
    try:
        template = await service.update_template(template_id, description=request.description)
        return TemplateResponse.model_validate(template)
    except NotFoundError:
        logger.info(f"Template not found for update: {template_id}")
        raise HTTPException(status_code=404, detail="Template not found")
    except TemplateServiceError as e:
        logger.warning(f"Template update failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating template: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/{template_id}", status_code=204, summary="Delete template")
async def delete_template(
    template_id: UUID,
    service: TemplateService = Depends(get_template_service),
) -> None:
    """Deactivate template."""
    try:
        await service.deactivate_template(template_id)
    except NotFoundError:
        logger.info(f"Template not found for deletion: {template_id}")
        raise HTTPException(status_code=404, detail="Template not found")
    except TemplateServiceError as e:
        logger.warning(f"Template deletion failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting template: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
