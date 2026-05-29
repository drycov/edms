from uuid import UUID

from sqlalchemy import select

from app.infrastructure.persistence.models import NotificationModel
from app.infrastructure.repositories.base import SQLAlchemyRepository


class NotificationRepository(SQLAlchemyRepository[NotificationModel]):
    model = NotificationModel

    async def list_for_recipient(
        self,
        recipient_id: UUID,
        *,
        limit: int,
        offset: int,
        unread_only: bool = False,
    ) -> list[NotificationModel]:
        statement = select(NotificationModel).where(NotificationModel.recipient_id == recipient_id)
        if unread_only:
            statement = statement.where(NotificationModel.read_at.is_(None))
        result = await self.session.execute(
            statement.order_by(NotificationModel.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())
