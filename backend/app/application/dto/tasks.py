from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.application.dto.common import ORMModel
from app.domain.shared.enums import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = None
    document_id: UUID | None = None
    assignee_id: UUID
    priority: str = "normal"
    due_at: datetime | None = None
    checklist: list[dict[str, object]] = []


class TaskRead(ORMModel):
    id: UUID
    title: str
    description: str | None
    document_id: UUID | None
    workflow_instance_id: UUID | None
    workflow_state: str | None
    assignee_id: UUID
    status: TaskStatus
    priority: str
    due_at: datetime | None
    sla_breached_at: datetime | None
    escalated_at: datetime | None
    escalation_level: int
    checklist: list[dict[str, object]]
    version: int


class TaskStatusUpdate(BaseModel):
    status: TaskStatus
