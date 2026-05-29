from __future__ import annotations

from hashlib import sha256
from pathlib import PurePath
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.documents import DocumentCreate, DocumentUpdate
from app.application.services.audit_service import AuditService
from app.core.config import Settings
from app.core.exceptions.http import NotFoundError
from app.domain.shared.enums import DocumentStatus
from app.infrastructure.persistence.models import DocumentFileModel, DocumentModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork
from app.infrastructure.storage.s3 import S3DocumentStorage


class DocumentService:
    def __init__(self, session: AsyncSession, settings: Settings | None = None) -> None:
        self.session = session
        self.uow = UnitOfWork(session)
        self.audit = AuditService(session)
        self.storage = S3DocumentStorage(settings) if settings else None

    async def create(self, data: DocumentCreate, *, actor_id: UUID) -> DocumentModel:
        document = DocumentModel(
            title=data.title,
            document_type=data.document_type,
            author_id=actor_id,
            owner_id=data.owner_id,
            department_id=data.department_id,
            category=data.category,
            tags=data.tags,
            metadata_=data.metadata,
            due_at=data.due_at,
        )
        await self.uow.documents.add(document)
        await self.audit.record(
            actor_id=actor_id,
            action="document.create",
            entity_type="document",
            entity_id=document.id,
            new_value={"title": document.title, "status": document.status.value},
        )
        await self.uow.commit()
        return document

    async def get(self, document_id: UUID) -> DocumentModel:
        document = await self.uow.documents.get(document_id)
        if document is None:
            raise NotFoundError("Document not found")
        return document

    async def list(self, *, limit: int, offset: int) -> list[DocumentModel]:
        return await self.uow.documents.list(limit=limit, offset=offset)

    async def update(
        self,
        document_id: UUID,
        data: DocumentUpdate,
        *,
        actor_id: UUID,
    ) -> DocumentModel:
        document = await self.get(document_id)
        old_value = {
            "title": document.title,
            "owner_id": str(document.owner_id),
            "metadata": document.metadata_,
        }
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(document, "metadata_" if field == "metadata" else field, value)
        document.version += 1
        await self.audit.record(
            actor_id=actor_id,
            action="document.update",
            entity_type="document",
            entity_id=document.id,
            old_value=old_value,
            new_value=updates,
        )
        await self.uow.commit()
        return document

    async def register(self, document_id: UUID, number: str, *, actor_id: UUID) -> DocumentModel:
        document = await self.get(document_id)
        document.registration_number = number
        document.status = DocumentStatus.REGISTERED
        document.version += 1
        await self.audit.record(
            actor_id=actor_id,
            action="document.register",
            entity_type="document",
            entity_id=document.id,
            new_value={"registration_number": number},
        )
        await self.uow.commit()
        return document

    async def upload_file(
        self,
        document_id: UUID,
        *,
        filename: str,
        content_type: str,
        content: bytes,
        actor_id: UUID,
    ) -> DocumentFileModel:
        if self.storage is None:
            raise RuntimeError("Document storage is not configured")

        document = await self.get(document_id)
        safe_filename = PurePath(filename).name
        checksum = sha256(content).hexdigest()
        object_key = f"documents/{document.id}/{uuid4()}-{safe_filename}"
        await self.storage.upload_bytes(
            object_key=object_key,
            data=content,
            content_type=content_type,
        )
        document_file = DocumentFileModel(
            document_id=document.id,
            bucket=self.storage.settings.minio_bucket_documents,
            object_key=object_key,
            filename=safe_filename,
            content_type=content_type,
            checksum_sha256=checksum,
            size_bytes=len(content),
        )
        await self.uow.document_files.add(document_file)
        await self.audit.record(
            actor_id=actor_id,
            action="document.file.upload",
            entity_type="document_file",
            entity_id=document_file.id,
            new_value={
                "document_id": str(document.id),
                "filename": safe_filename,
                "checksum_sha256": checksum,
                "size_bytes": len(content),
            },
        )
        await self.uow.commit()
        return document_file

    async def list_files(self, document_id: UUID) -> list[DocumentFileModel]:
        await self.get(document_id)
        return await self.uow.document_files.list_by_document(document_id)

    async def get_file_url(self, file_id: UUID) -> str:
        if self.storage is None:
            raise RuntimeError("Document storage is not configured")

        document_file = await self.uow.document_files.get(file_id)
        if document_file is None:
            raise NotFoundError("Document file not found")
        return await self.storage.async_presigned_get_url(document_file.object_key)
