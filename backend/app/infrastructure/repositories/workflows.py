from sqlalchemy import select

from app.infrastructure.persistence.models import (
    ApprovalActionModel,
    WorkflowInstanceModel,
    WorkflowTemplateModel,
)
from app.infrastructure.repositories.base import SQLAlchemyRepository


class WorkflowTemplateRepository(SQLAlchemyRepository[WorkflowTemplateModel]):
    model = WorkflowTemplateModel

    async def find_by_code(self, code: str) -> WorkflowTemplateModel | None:
        result = await self.session.execute(
            select(WorkflowTemplateModel).where(WorkflowTemplateModel.code == code)
        )
        return result.scalar_one_or_none()


class WorkflowInstanceRepository(SQLAlchemyRepository[WorkflowInstanceModel]):
    model = WorkflowInstanceModel


class ApprovalActionRepository(SQLAlchemyRepository[ApprovalActionModel]):
    model = ApprovalActionModel

