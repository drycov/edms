from datetime import datetime

from sqlalchemy import select

from app.infrastructure.persistence.models import IntegrationOutboxModel, WebhookSubscriptionModel
from app.infrastructure.repositories.base import SQLAlchemyRepository


class WebhookSubscriptionRepository(SQLAlchemyRepository[WebhookSubscriptionModel]):
    model = WebhookSubscriptionModel

    async def list_active_for_event(self, event_type: str) -> list[WebhookSubscriptionModel]:
        result = await self.session.execute(
            select(WebhookSubscriptionModel)
            .where(WebhookSubscriptionModel.is_active.is_(True))
            .where(WebhookSubscriptionModel.event_types.contains([event_type]))
        )
        return list(result.scalars().all())


class IntegrationOutboxRepository(SQLAlchemyRepository[IntegrationOutboxModel]):
    model = IntegrationOutboxModel

    async def list_pending_due(
        self,
        *,
        now: datetime,
        limit: int,
    ) -> list[IntegrationOutboxModel]:
        result = await self.session.execute(
            select(IntegrationOutboxModel)
            .where(IntegrationOutboxModel.status == "pending")
            .where(IntegrationOutboxModel.attempts < IntegrationOutboxModel.max_attempts)
            .where(
                (IntegrationOutboxModel.next_attempt_at.is_(None))
                | (IntegrationOutboxModel.next_attempt_at <= now)
            )
            .order_by(IntegrationOutboxModel.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
