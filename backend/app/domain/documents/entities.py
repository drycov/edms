from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.domain.shared.entities import DomainEvent
from app.domain.shared.enums import DocumentStatus


@dataclass(slots=True)
class Document:
    title: str
    document_type: str
    author_id: UUID
    owner_id: UUID
    department_id: UUID
    id: UUID = field(default_factory=uuid4)
    registration_number: str | None = None
    status: DocumentStatus = DocumentStatus.DRAFT
    category: str | None = None
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)
    due_at: datetime | None = None
    version: int = 1

    def register(self, registration_number: str) -> DomainEvent:
        self.registration_number = registration_number
        self.status = DocumentStatus.REGISTERED
        return DomainEvent(
            name="document.registered",
            aggregate_id=self.id,
            payload={"registration_number": registration_number},
        )

    def submit_for_approval(self) -> DomainEvent:
        self.status = DocumentStatus.ON_APPROVAL
        return DomainEvent(name="document.submitted_for_approval", aggregate_id=self.id, payload={})

