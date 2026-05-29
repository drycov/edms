from uuid import UUID

from pydantic import BaseModel

from app.application.dto.common import ORMModel
from app.domain.shared.enums import ApprovalDecision, WorkflowInstanceStatus


class WorkflowTemplateCreate(BaseModel):
    name: str
    code: str
    definition: dict[str, object]


class WorkflowTemplateRead(ORMModel):
    id: UUID
    name: str
    code: str
    definition: dict[str, object]
    is_active: bool


class WorkflowStartRequest(BaseModel):
    template_code: str
    document_id: UUID
    context: dict[str, object] = {}


class WorkflowInstanceRead(ORMModel):
    id: UUID
    template_id: UUID
    document_id: UUID
    current_state: str
    status: WorkflowInstanceStatus
    context: dict[str, object]


class ApprovalActionCreate(BaseModel):
    workflow_instance_id: UUID
    document_id: UUID
    decision: ApprovalDecision
    comment: str | None = None
    delegated_to_id: UUID | None = None

