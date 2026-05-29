from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions.http import NotFoundError
from app.infrastructure.persistence.models import NotificationModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)

    async def create_in_app(
        self,
        *,
        recipient_id: UUID,
        subject: str,
        payload: dict[str, object],
    ) -> NotificationModel:
        notification = NotificationModel(
            recipient_id=recipient_id,
            channel="in_app",
            subject=subject,
            payload=payload,
            delivered_at=datetime.now(tz=UTC),
        )
        await self.uow.notifications.add(notification)
        return notification

    async def list_for_user(
        self,
        user_id: UUID,
        *,
        limit: int,
        offset: int,
        unread_only: bool = False,
    ) -> list[NotificationModel]:
        return await self.uow.notifications.list_for_recipient(
            user_id,
            limit=limit,
            offset=offset,
            unread_only=unread_only,
        )

    async def mark_read(self, notification_id: UUID, *, actor_id: UUID) -> NotificationModel:
        notification = await self.uow.notifications.get(notification_id)
        if notification is None or notification.recipient_id != actor_id:
            raise NotFoundError("Notification not found")
        notification.read_at = datetime.now(tz=UTC)
        await self.uow.commit()
        return notification

