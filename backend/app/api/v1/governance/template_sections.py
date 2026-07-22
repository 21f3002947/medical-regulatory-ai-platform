"""Template Section API endpoints."""
import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import db_manager
from app.repositories.document_registry import TemplateSectionRepository, TemplateRepository
from app.repositories.base import NotFoundError, IntegrityError
from app.services.governance import TemplateSectionService, SectionServiceError, HierarchyDepthError
from app.schemas.governance import (
    TemplateSectionCreateRequest, TemplateSectionUpdateRequest, TemplateSectionResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["sections"])

async def get_db_session() -> AsyncSession:
    """Get database session."""
    SessionLocal = db_manager.get_session()

    async with SessionLocal() as session:
        yield session

async def get_section_service(session: AsyncSession = Depends(get_db_session)) -> TemplateSectionService:
    section_repo = TemplateSectionRepository(session)
    template_repo = TemplateRepository(session)
    return TemplateSectionService(section_repo, template_repo)

@router.post("/templates/{template_id}/sections", response_model=TemplateSectionResponse, status_code=201, summary="Create section")
async def create_section(
    template_id: UUID,
    request: TemplateSectionCreateRequest,
    service: TemplateSectionService = Depends(get_section_service),
) -> TemplateSectionResponse:
    """Create template section."""
    try:
        section = await service.create_section(
            template_id=template_id,
            section_number=request.section_number,
            section_title=request.section_title,
            parent_section_id=request.parent_section_id,
            display_order=request.display_order,
            required_flag=request.required_flag,
            expected_evidence_type_id=request.expected_evidence_type_id,
        )
        return TemplateSectionResponse.model_validate(section)
    except NotFoundError:
        logger.info(f"Template not found: {template_id}")
        raise HTTPException(status_code=404, detail="Template not found")
    except HierarchyDepthError as e:
        logger.warning(f"Hierarchy depth exceeded: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except IntegrityError as e:
        logger.warning(f"Section creation failed: {str(e)}")
        raise HTTPException(status_code=409, detail=str(e))
    except SectionServiceError as e:
        logger.warning(f"Section creation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating section: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/templates/{template_id}/sections", response_model=list[TemplateSectionResponse], summary="List sections")
async def list_sections(
    template_id: UUID,
    service: TemplateSectionService = Depends(get_section_service),
) -> list[TemplateSectionResponse]:
    """List template sections."""
    try:
        sections = await service.get_sections(template_id)
        return [TemplateSectionResponse.model_validate(s) for s in sections]
    except NotFoundError:
        logger.info(f"Template not found: {template_id}")
        raise HTTPException(status_code=404, detail="Template not found")
    except Exception as e:
        logger.error(f"Error listing sections: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/template-sections/{section_id}", response_model=TemplateSectionResponse, summary="Get section")
async def get_section(
    section_id: UUID,
    service: TemplateSectionService = Depends(get_section_service),
) -> TemplateSectionResponse:
    """Get section by ID."""
    try:
        section = await service.get_section(section_id)
        return TemplateSectionResponse.model_validate(section)
    except NotFoundError:
        logger.info(f"Section not found: {section_id}")
        raise HTTPException(status_code=404, detail="Section not found")
    except Exception as e:
        logger.error(f"Error retrieving section: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/template-sections/{section_id}", response_model=TemplateSectionResponse, summary="Update section")
async def update_section(
    section_id: UUID,
    request: TemplateSectionUpdateRequest,
    service: TemplateSectionService = Depends(get_section_service),
) -> TemplateSectionResponse:
    """Update section metadata."""
    try:
        section = await service.update_section(
            section_id=section_id,
            section_title=request.section_title,
            display_order=request.display_order,
            required_flag=request.required_flag,
        )
        return TemplateSectionResponse.model_validate(section)
    except NotFoundError:
        logger.info(f"Section not found for update: {section_id}")
        raise HTTPException(status_code=404, detail="Section not found")
    except SectionServiceError as e:
        logger.warning(f"Section update failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating section: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/template-sections/{section_id}", status_code=204, summary="Delete section")
async def delete_section(
    section_id: UUID,
    service: TemplateSectionService = Depends(get_section_service),
) -> None:
    """Deactivate section."""
    try:
        await service.deactivate_section(section_id)
    except NotFoundError:
        logger.info(f"Section not found for deletion: {section_id}")
        raise HTTPException(status_code=404, detail="Section not found")
    except SectionServiceError as e:
        logger.warning(f"Section deletion failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting section: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
