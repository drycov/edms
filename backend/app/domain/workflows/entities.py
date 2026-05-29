from dataclasses import dataclass, field
from uuid import UUID, uuid4

from app.domain.shared.enums import WorkflowInstanceStatus


@dataclass(slots=True)
class WorkflowNode:
    key: str
    node_type: str
    assignee_strategy: str | None = None
    sla_hours: int | None = None
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass(slots=True)
class WorkflowTemplate:
    name: str
    definition: dict[str, object]
    id: UUID = field(default_factory=uuid4)
    is_active: bool = True


@dataclass(slots=True)
class WorkflowInstance:
    template_id: UUID
    document_id: UUID
    current_state: str
    id: UUID = field(default_factory=uuid4)
    status: WorkflowInstanceStatus = WorkflowInstanceStatus.RUNNING
    context: dict[str, object] = field(default_factory=dict)

