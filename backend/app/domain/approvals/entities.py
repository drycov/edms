from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.domain.shared.enums import ApprovalDecision


@dataclass(slots=True)
class ApprovalAction:
    workflow_instance_id: UUID
    document_id: UUID
    actor_id: UUID
    decision: ApprovalDecision
    id: UUID = field(default_factory=uuid4)
    comment: str | None = None
    delegated_to_id: UUID | None = None
    decided_at: datetime | None = None

