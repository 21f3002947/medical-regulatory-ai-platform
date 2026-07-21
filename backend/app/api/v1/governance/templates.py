"""Template API endpoints."""
import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import db_manager
from app.repositories.document_registry import TemplateRepository, TemplateSectionRepository
from app.services.governance import TemplateService, MetadataValidationService
from app.schemas.governance import (
    TemplateCreateRequest, TemplateUpdateRequest, TemplateResponse, TemplateListResponse,
    PaginatedResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/templates", tags=["templates"])

async def get_db_session() -> AsyncSession:
    async with db_manager.get_session() as session:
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
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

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
    except Exception:
        raise HTTPException(status_code=404, detail="Template not found")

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
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{template_id}", status_code=204, summary="Delete template")
async def delete_template(
    template_id: UUID,
    service: TemplateService = Depends(get_template_service),
) -> None:
    """Deactivate template."""
    try:
        await service.deactivate_template(template_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
