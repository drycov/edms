from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.audit_service import AuditService
from app.application.services.notification_service import NotificationService
from app.infrastructure.persistence.models import TaskModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class EscalationService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)
        self.audit = AuditService(session)
        self.notifications = NotificationService(session)

    async def escalate_overdue_tasks(
        self,
        *,
        limit: int = 100,
        actor_id: UUID | None = None,
    ) -> list[TaskModel]:
        now = datetime.now(tz=UTC)
        overdue_tasks = await self.uow.tasks.list_overdue_open(now=now, limit=limit)
        for task in overdue_tasks:
            task.sla_breached_at = task.sla_breached_at or now
            task.escalated_at = now
            task.escalation_level += 1
            task.priority = "high" if task.priority == "normal" else task.priority
            task.version += 1

            await self.notifications.create_in_app(
                recipient_id=task.assignee_id,
                subject="SLA breached",
                payload={
                    "task_id": str(task.id),
                    "document_id": str(task.document_id) if task.document_id else None,
                    "due_at": task.due_at.isoformat() if task.due_at else None,
                    "escalation_level": task.escalation_level,
                },
            )
            await self.audit.record(
                actor_id=actor_id,
                action="task.sla_escalate",
                entity_type="task",
                entity_id=task.id,
                new_value={
                    "sla_breached_at": task.sla_breached_at.isoformat(),
                    "escalated_at": task.escalated_at.isoformat(),
                    "escalation_level": task.escalation_level,
                },
            )
        await self.uow.commit()
        return overdue_tasks
