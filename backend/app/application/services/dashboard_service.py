from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.dashboard import DashboardSummary
from app.domain.shared.enums import DocumentStatus, TaskStatus, WorkflowInstanceStatus
from app.infrastructure.persistence.models import (
    DocumentModel,
    NotificationModel,
    TaskModel,
    WorkflowInstanceModel,
)


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def summary_for_user(self, user_id: UUID) -> DashboardSummary:
        now = datetime.now(tz=UTC)
        documents_total = await self._count(select(func.count()).select_from(DocumentModel))
        documents_on_approval = await self._count(
            select(func.count())
            .select_from(DocumentModel)
            .where(DocumentModel.status == DocumentStatus.ON_APPROVAL)
        )
        documents_approved = await self._count(
            select(func.count())
            .select_from(DocumentModel)
            .where(DocumentModel.status == DocumentStatus.APPROVED)
        )
        my_open_tasks = await self._count(
            select(func.count())
            .select_from(TaskModel)
            .where(TaskModel.assignee_id == user_id)
            .where(TaskModel.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]))
        )
        my_overdue_tasks = await self._count(
            select(func.count())
            .select_from(TaskModel)
            .where(TaskModel.assignee_id == user_id)
            .where(TaskModel.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]))
            .where(TaskModel.due_at.is_not(None))
            .where(TaskModel.due_at < now)
        )
        unread_notifications = await self._count(
            select(func.count())
            .select_from(NotificationModel)
            .where(NotificationModel.recipient_id == user_id)
            .where(NotificationModel.read_at.is_(None))
        )
        active_workflows = await self._count(
            select(func.count())
            .select_from(WorkflowInstanceModel)
            .where(WorkflowInstanceModel.status == WorkflowInstanceStatus.RUNNING)
        )
        return DashboardSummary(
            documents_total=documents_total,
            documents_on_approval=documents_on_approval,
            documents_approved=documents_approved,
            my_open_tasks=my_open_tasks,
            my_overdue_tasks=my_overdue_tasks,
            unread_notifications=unread_notifications,
            active_workflows=active_workflows,
        )

    async def _count(self, statement) -> int:  # type: ignore[no-untyped-def]
        result = await self.session.execute(statement)
        return int(result.scalar_one())
