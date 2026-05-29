from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import IdResponse
from app.application.dto.workflows import ApprovalActionCreate
from app.application.services.workflow_service import WorkflowService
from app.infrastructure.auth.rbac import Principal

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.post("", response_model=IdResponse)
async def create_approval_action(
    data: ApprovalActionCreate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> IdResponse:
    action = await WorkflowService(session).approve(data, actor_id=UUID(principal.user_id))
    return IdResponse(id=action.id)

