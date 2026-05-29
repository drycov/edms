from uuid import UUID

from sqlalchemy import Select, String, func, or_, select

from app.infrastructure.persistence.models import DocumentFileModel, DocumentModel
from app.infrastructure.repositories.base import SQLAlchemyRepository


class DocumentRepository(SQLAlchemyRepository[DocumentModel]):
    model = DocumentModel

    async def find_by_registration_number(self, number: str) -> DocumentModel | None:
        result = await self.session.execute(
            select(DocumentModel).where(DocumentModel.registration_number == number)
        )
        return result.scalar_one_or_none()

    async def list_by_department(
        self,
        department_id: UUID,
        *,
        limit: int,
        offset: int,
    ) -> list[DocumentModel]:
        result = await self.session.execute(
            select(DocumentModel)
            .where(DocumentModel.department_id == department_id)
            .order_by(DocumentModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def search(
        self,
        *,
        query: str | None,
        status: object | None,
        document_type: str | None,
        department_id: UUID | None,
        category: str | None,
        tags: list[str],
        limit: int,
        offset: int,
    ) -> tuple[int, list[DocumentModel]]:
        statement = select(DocumentModel)
        statement = self._apply_search_filters(
            statement,
            query=query,
            status=status,
            document_type=document_type,
            department_id=department_id,
            category=category,
            tags=tags,
        )
        count_statement = select(func.count()).select_from(statement.subquery())
        total_result = await self.session.execute(count_statement)

        statement = statement.order_by(DocumentModel.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return int(total_result.scalar_one()), list(result.scalars().all())

    def _apply_search_filters(
        self,
        statement: Select[tuple[DocumentModel]],
        *,
        query: str | None,
        status: object | None,
        document_type: str | None,
        department_id: UUID | None,
        category: str | None,
        tags: list[str],
    ) -> Select[tuple[DocumentModel]]:
        if query:
            vector = func.to_tsvector(
                "simple",
                func.concat_ws(
                    " ",
                    DocumentModel.title,
                    DocumentModel.registration_number,
                    DocumentModel.document_type,
                    DocumentModel.category,
                    func.cast(DocumentModel.metadata_, String),
                ),
            )
            ts_query = func.websearch_to_tsquery("simple", query)
            like_query = f"%{query}%"
            statement = statement.where(
                or_(
                    vector.op("@@")(ts_query),
                    DocumentModel.title.ilike(like_query),
                    DocumentModel.registration_number.ilike(like_query),
                )
            )
        if status is not None:
            statement = statement.where(DocumentModel.status == status)
        if document_type:
            statement = statement.where(DocumentModel.document_type == document_type)
        if department_id:
            statement = statement.where(DocumentModel.department_id == department_id)
        if category:
            statement = statement.where(DocumentModel.category == category)
        if tags:
            statement = statement.where(DocumentModel.tags.contains(tags))
        return statement


class DocumentFileRepository(SQLAlchemyRepository[DocumentFileModel]):
    model = DocumentFileModel

    async def list_by_document(self, document_id: UUID) -> list[DocumentFileModel]:
        result = await self.session.execute(
            select(DocumentFileModel)
            .where(DocumentFileModel.document_id == document_id)
            .order_by(DocumentFileModel.created_at.desc())
        )
        return list(result.scalars().all())
