from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.documents import (
    DocumentCreate,
    DocumentFileRead,
    DocumentFileUrl,
    DocumentRead,
    DocumentRegisterRequest,
    DocumentUpdate,
)
from app.application.services.document_service import DocumentService
from app.core.config import Settings, get_settings
from app.infrastructure.auth.rbac import Principal

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentRead)
async def create_document(
    data: DocumentCreate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DocumentRead:
    document = await DocumentService(session).create(data, actor_id=UUID(principal.user_id))
    return DocumentRead.model_validate(document)


@router.get("", response_model=list[DocumentRead])
async def list_documents(
    page: PageParams = Depends(),
    _: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[DocumentRead]:
    documents = await DocumentService(session).list(limit=page.limit, offset=page.offset)
    return [DocumentRead.model_validate(document) for document in documents]


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: UUID,
    _: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DocumentRead:
    document = await DocumentService(session).get(document_id)
    return DocumentRead.model_validate(document)


@router.patch("/{document_id}", response_model=DocumentRead)
async def update_document(
    document_id: UUID,
    data: DocumentUpdate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DocumentRead:
    document = await DocumentService(session).update(
        document_id,
        data,
        actor_id=UUID(principal.user_id),
    )
    return DocumentRead.model_validate(document)


@router.post("/{document_id}/register", response_model=DocumentRead)
async def register_document(
    document_id: UUID,
    data: DocumentRegisterRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DocumentRead:
    document = await DocumentService(session).register(
        document_id,
        data.registration_number,
        actor_id=UUID(principal.user_id),
    )
    return DocumentRead.model_validate(document)


@router.post("/{document_id}/files", response_model=DocumentFileRead)
async def upload_document_file(
    document_id: UUID,
    upload: UploadFile = File(...),
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
    settings: Settings = Depends(get_settings),
) -> DocumentFileRead:
    content = await upload.read()
    document_file = await DocumentService(session, settings).upload_file(
        document_id,
        filename=upload.filename or "attachment.bin",
        content_type=upload.content_type or "application/octet-stream",
        content=content,
        actor_id=UUID(principal.user_id),
    )
    return DocumentFileRead.model_validate(document_file)


@router.get("/{document_id}/files", response_model=list[DocumentFileRead])
async def list_document_files(
    document_id: UUID,
    _: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[DocumentFileRead]:
    files = await DocumentService(session).list_files(document_id)
    return [DocumentFileRead.model_validate(item) for item in files]


@router.get("/files/{file_id}/signed-url", response_model=DocumentFileUrl)
async def get_document_file_url(
    file_id: UUID,
    _: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
    settings: Settings = Depends(get_settings),
) -> DocumentFileUrl:
    url = await DocumentService(session, settings).get_file_url(file_id)
    return DocumentFileUrl(url=url)
