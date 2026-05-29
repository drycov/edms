from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.notifications import NotificationRead
from app.application.services.notification_service import NotificationService
from app.infrastructure.auth.rbac import Principal

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationRead])
async def list_notifications(
    page: PageParams = Depends(),
    unread_only: bool = Query(default=False),
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[NotificationRead]:
    notifications = await NotificationService(session).list_for_user(
        UUID(principal.user_id),
        limit=page.limit,
        offset=page.offset,
        unread_only=unread_only,
    )
    return [NotificationRead.model_validate(item) for item in notifications]


@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_read(
    notification_id: UUID,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> NotificationRead:
    notification = await NotificationService(session).mark_read(
        notification_id,
        actor_id=UUID(principal.user_id),
    )
    return NotificationRead.model_validate(notification)
