from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.application.dto.common import ORMModel
from app.domain.shared.enums import DocumentStatus


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    document_type: str
    owner_id: UUID
    department_id: UUID
    category: str | None = None
    tags: list[str] = []
    metadata: dict[str, object] = {}
    due_at: datetime | None = None


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    owner_id: UUID | None = None
    category: str | None = None
    tags: list[str] | None = None
    metadata: dict[str, object] | None = None
    due_at: datetime | None = None


class DocumentRead(ORMModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    registration_number: str | None
    title: str
    document_type: str
    status: DocumentStatus
    author_id: UUID
    owner_id: UUID
    department_id: UUID
    category: str | None
    tags: list[str]
    metadata: dict[str, object] = Field(validation_alias="metadata_")
    due_at: datetime | None
    version: int


class DocumentRegisterRequest(BaseModel):
    registration_number: str


class DocumentFileRead(ORMModel):
    id: UUID
    document_id: UUID
    bucket: str
    object_key: str
    filename: str
    content_type: str
    checksum_sha256: str
    size_bytes: int


class DocumentFileUrl(BaseModel):
    url: str
