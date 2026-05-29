from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.repositories.documents import DocumentFileRepository, DocumentRepository
from app.infrastructure.repositories.integrations import (
    IntegrationOutboxRepository,
    WebhookSubscriptionRepository,
)
from app.infrastructure.repositories.notifications import NotificationRepository
from app.infrastructure.repositories.tasks import TaskRepository
from app.infrastructure.repositories.users import DepartmentRepository, UserRepository
from app.infrastructure.repositories.workflows import (
    ApprovalActionRepository,
    WorkflowInstanceRepository,
    WorkflowTemplateRepository,
)


class UnitOfWork:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.documents = DocumentRepository(session)
        self.document_files = DocumentFileRepository(session)
        self.tasks = TaskRepository(session)
        self.notifications = NotificationRepository(session)
        self.webhook_subscriptions = WebhookSubscriptionRepository(session)
        self.integration_outbox = IntegrationOutboxRepository(session)
        self.users = UserRepository(session)
        self.departments = DepartmentRepository(session)
        self.workflow_templates = WorkflowTemplateRepository(session)
        self.workflow_instances = WorkflowInstanceRepository(session)
        self.approvals = ApprovalActionRepository(session)

    async def __aenter__(self) -> "UnitOfWork":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
