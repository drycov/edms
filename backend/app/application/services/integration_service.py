from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.integrations import (
    IntegrationEventPublish,
    WebhookSubscriptionCreate,
    WebhookSubscriptionUpdate,
)
from app.application.services.audit_service import AuditService
from app.core.exceptions.http import NotFoundError
from app.infrastructure.integrations.webhooks import WebhookHttpClient
from app.infrastructure.persistence.models import IntegrationOutboxModel, WebhookSubscriptionModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class IntegrationService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)
        self.audit = AuditService(session)

    async def create_subscription(
        self,
        data: WebhookSubscriptionCreate,
        *,
        actor_id: UUID,
    ) -> WebhookSubscriptionModel:
        subscription = WebhookSubscriptionModel(
            name=data.name,
            target_url=str(data.target_url),
            secret=data.secret,
            event_types=data.event_types,
            is_active=True,
        )
        await self.uow.webhook_subscriptions.add(subscription)
        await self.audit.record(
            actor_id=actor_id,
            action="integration.webhook_subscription.create",
            entity_type="webhook_subscription",
            entity_id=subscription.id,
            new_value={"name": subscription.name, "event_types": subscription.event_types},
        )
        await self.uow.commit()
        return subscription

    async def list_subscriptions(
        self,
        *,
        limit: int,
        offset: int,
    ) -> list[WebhookSubscriptionModel]:
        return await self.uow.webhook_subscriptions.list(limit=limit, offset=offset)

    async def update_subscription(
        self,
        subscription_id: UUID,
        data: WebhookSubscriptionUpdate,
        *,
        actor_id: UUID,
    ) -> WebhookSubscriptionModel:
        subscription = await self.uow.webhook_subscriptions.get(subscription_id)
        if subscription is None:
            raise NotFoundError("Webhook subscription not found")
        old_value = {
            "name": subscription.name,
            "target_url": subscription.target_url,
            "event_types": subscription.event_types,
            "is_active": subscription.is_active,
        }
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(subscription, field, str(value) if field == "target_url" and value else value)
        subscription.version += 1
        await self.audit.record(
            actor_id=actor_id,
            action="integration.webhook_subscription.update",
            entity_type="webhook_subscription",
            entity_id=subscription.id,
            old_value=old_value,
            new_value=updates,
        )
        await self.uow.commit()
        return subscription

    async def publish_event(
        self,
        data: IntegrationEventPublish,
        *,
        actor_id: UUID | None,
    ) -> IntegrationOutboxModel:
        event = IntegrationOutboxModel(
            event_type=data.event_type,
            payload=data.payload,
            headers=data.headers,
            status="pending",
        )
        await self.uow.integration_outbox.add(event)
        await self.audit.record(
            actor_id=actor_id,
            action="integration.event.publish",
            entity_type="integration_outbox",
            entity_id=event.id,
            new_value={"event_type": event.event_type},
        )
        await self.uow.commit()
        return event


class IntegrationDispatcher:
    def __init__(self, session: AsyncSession, client: WebhookHttpClient | None = None) -> None:
        self.uow = UnitOfWork(session)
        self.client = client or WebhookHttpClient()

    async def dispatch_due(self, *, limit: int = 100) -> int:
        now = datetime.now(tz=UTC)
        events = await self.uow.integration_outbox.list_pending_due(now=now, limit=limit)
        delivered_count = 0
        for event in events:
            delivered = await self._dispatch_event(event)
            if delivered:
                delivered_count += 1
        await self.uow.commit()
        return delivered_count

    async def _dispatch_event(self, event: IntegrationOutboxModel) -> bool:
        subscriptions = await self.uow.webhook_subscriptions.list_active_for_event(event.event_type)
        if not subscriptions:
            event.status = "processed"
            event.processed_at = datetime.now(tz=UTC)
            return True

        try:
            for subscription in subscriptions:
                await self.client.post(
                    url=subscription.target_url,
                    payload={
                        "event_id": str(event.id),
                        "event_type": event.event_type,
                        "payload": event.payload,
                        "created_at": event.created_at.isoformat(),
                    },
                    headers={
                        "x-dms-event-id": str(event.id),
                        "x-dms-event-type": event.event_type,
                    },
                    secret=subscription.secret,
                )
        except Exception as exc:  # noqa: BLE001
            event.attempts += 1
            event.last_error = str(exc)
            event.next_attempt_at = datetime.now(tz=UTC) + timedelta(
                minutes=min(60, 2**event.attempts)
            )
            if event.attempts >= event.max_attempts:
                event.status = "failed"
            return False

        event.attempts += 1
        event.status = "processed"
        event.processed_at = datetime.now(tz=UTC)
        event.last_error = None
        return True

