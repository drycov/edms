from uuid import UUID

from pydantic import BaseModel, Field

from app.application.dto.documents import DocumentRead
from app.domain.shared.enums import DocumentStatus


class DocumentSearchFilters(BaseModel):
    q: str | None = Field(default=None, min_length=1)
    status: DocumentStatus | None = None
    document_type: str | None = None
    department_id: UUID | None = None
    category: str | None = None
    tags: list[str] = []
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)


class DocumentSearchResponse(BaseModel):
    engine: str
    total: int
    items: list[DocumentRead]

