import json
from typing import Protocol

import nats

from app.core.config import Settings
from app.domain.shared.entities import DomainEvent


class EventBus(Protocol):
    async def publish(self, subject: str, payload: dict[str, object]) -> None: ...


class NatsEventBus:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def publish(self, subject: str, payload: dict[str, object]) -> None:
        nc = await nats.connect(self.settings.nats_url)
        try:
            await nc.publish(subject, json.dumps(payload, default=str).encode("utf-8"))
        finally:
            await nc.close()


async def publish_domain_event(bus: EventBus, event: DomainEvent) -> None:
    await bus.publish(
        event.name,
        {
            "event_id": event.event_id,
            "aggregate_id": event.aggregate_id,
            "occurred_at": event.occurred_at,
            "payload": event.payload,
        },
    )

