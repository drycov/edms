from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.dashboard import DashboardSummary
from app.application.services.dashboard_service import DashboardService
from app.infrastructure.auth.rbac import Principal

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> DashboardSummary:
    return await DashboardService(session).summary_for_user(UUID(principal.user_id))
