from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.search import DocumentSearchFilters, DocumentSearchResponse
from app.application.services.search_service import SearchService
from app.domain.shared.enums import DocumentStatus

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/documents", response_model=DocumentSearchResponse)
async def search_documents(
    q: str | None = Query(default=None, min_length=1),
    status: DocumentStatus | None = Query(default=None),
    document_type: str | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    category: str | None = Query(default=None),
    tags: list[str] = Query(default=[]),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: object = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DocumentSearchResponse:
    filters = DocumentSearchFilters(
        q=q,
        status=status,
        document_type=document_type,
        department_id=department_id,
        category=category,
        tags=tags,
        limit=limit,
        offset=offset,
    )
    return await SearchService(session).search_documents(filters)
