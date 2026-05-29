from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.workflows import (
    WorkflowInstanceRead,
    WorkflowStartRequest,
    WorkflowTemplateCreate,
    WorkflowTemplateRead,
)
from app.application.services.workflow_service import WorkflowService
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import Principal, require_roles

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post(
    "/templates",
    response_model=WorkflowTemplateRead,
    dependencies=[Depends(require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN))],
)
async def create_template(
    data: WorkflowTemplateCreate,
    session: AsyncSession = Depends(db_session),
) -> WorkflowTemplateRead:
    template = await WorkflowService(session).create_template(data)
    return WorkflowTemplateRead.model_validate(template)


@router.post("/start", response_model=WorkflowInstanceRead)
async def start_workflow(
    data: WorkflowStartRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> WorkflowInstanceRead:
    instance = await WorkflowService(session).start(data, actor_id=UUID(principal.user_id))
    return WorkflowInstanceRead.model_validate(instance)
