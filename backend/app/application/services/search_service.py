from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.documents import DocumentRead
from app.application.dto.search import DocumentSearchFilters, DocumentSearchResponse
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class SearchService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)

    async def search_documents(self, filters: DocumentSearchFilters) -> DocumentSearchResponse:
        total, documents = await self.uow.documents.search(
            query=filters.q,
            status=filters.status,
            document_type=filters.document_type,
            department_id=filters.department_id,
            category=filters.category,
            tags=filters.tags,
            limit=filters.limit,
            offset=filters.offset,
        )
        return DocumentSearchResponse(
            engine="postgres-full-text",
            total=total,
            items=[DocumentRead.model_validate(document) for document in documents],
        )
