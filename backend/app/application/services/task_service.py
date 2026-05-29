from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.tasks import TaskCreate
from app.application.services.audit_service import AuditService
from app.application.services.notification_service import NotificationService
from app.core.exceptions.http import NotFoundError
from app.domain.shared.enums import TaskStatus
from app.infrastructure.persistence.models import TaskModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)
        self.audit = AuditService(session)
        self.notifications = NotificationService(session)

    async def create(self, data: TaskCreate, *, actor_id: UUID) -> TaskModel:
        task = TaskModel(
            title=data.title,
            description=data.description,
            document_id=data.document_id,
            assignee_id=data.assignee_id,
            status=TaskStatus.TODO,
            priority=data.priority,
            due_at=data.due_at,
            checklist=data.checklist,
        )
        await self.uow.tasks.add(task)
        await self.notifications.create_in_app(
            recipient_id=data.assignee_id,
            subject="New task assigned",
            payload={"task_id": str(task.id), "title": task.title},
        )
        await self.audit.record(
            actor_id=actor_id,
            action="task.create",
            entity_type="task",
            entity_id=task.id,
            new_value={"assignee_id": str(task.assignee_id), "title": task.title},
        )
        await self.uow.commit()
        return task

    async def list_for_user(
        self,
        user_id: UUID,
        *,
        limit: int,
        offset: int,
        status: TaskStatus | None,
    ) -> list[TaskModel]:
        return await self.uow.tasks.list_for_assignee(
            user_id,
            limit=limit,
            offset=offset,
            status=status,
        )

    async def update_status(
        self,
        task_id: UUID,
        *,
        actor_id: UUID,
        status: TaskStatus,
    ) -> TaskModel:
        task = await self.uow.tasks.get(task_id)
        if task is None or task.assignee_id != actor_id:
            raise NotFoundError("Task not found")
        old_status = task.status
        task.status = status
        task.version += 1
        await self.audit.record(
            actor_id=actor_id,
            action="task.status_update",
            entity_type="task",
            entity_id=task.id,
            old_value={"status": old_status.value},
            new_value={"status": status.value},
        )
        await self.uow.commit()
        return task
