from datetime import datetime
from uuid import UUID

from sqlalchemy import select

from app.domain.shared.enums import TaskStatus
from app.infrastructure.persistence.models import TaskModel
from app.infrastructure.repositories.base import SQLAlchemyRepository


class TaskRepository(SQLAlchemyRepository[TaskModel]):
    model = TaskModel

    async def list_for_assignee(
        self,
        assignee_id: UUID,
        *,
        limit: int,
        offset: int,
        status: TaskStatus | None = None,
    ) -> list[TaskModel]:
        statement = select(TaskModel).where(TaskModel.assignee_id == assignee_id)
        if status is not None:
            statement = statement.where(TaskModel.status == status)
        result = await self.session.execute(
            statement.order_by(TaskModel.due_at.asc().nullslast(), TaskModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def list_open_for_workflow_state(
        self,
        workflow_instance_id: UUID,
        workflow_state: str,
    ) -> list[TaskModel]:
        result = await self.session.execute(
            select(TaskModel)
            .where(TaskModel.workflow_instance_id == workflow_instance_id)
            .where(TaskModel.workflow_state == workflow_state)
            .where(TaskModel.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]))
        )
        return list(result.scalars().all())

    async def get_open_for_assignee_state(
        self,
        *,
        workflow_instance_id: UUID,
        workflow_state: str,
        assignee_id: UUID,
    ) -> TaskModel | None:
        result = await self.session.execute(
            select(TaskModel)
            .where(TaskModel.workflow_instance_id == workflow_instance_id)
            .where(TaskModel.workflow_state == workflow_state)
            .where(TaskModel.assignee_id == assignee_id)
            .where(TaskModel.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]))
        )
        return result.scalar_one_or_none()

    async def list_overdue_open(
        self,
        *,
        now: datetime,
        limit: int,
    ) -> list[TaskModel]:
        result = await self.session.execute(
            select(TaskModel)
            .where(TaskModel.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]))
            .where(TaskModel.due_at.is_not(None))
            .where(TaskModel.due_at < now)
            .where(TaskModel.escalated_at.is_(None))
            .order_by(TaskModel.due_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
