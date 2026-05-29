from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl

from app.application.dto.common import ORMModel


class WebhookSubscriptionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    target_url: HttpUrl
    secret: str | None = Field(default=None, max_length=255)
    event_types: list[str] = Field(min_length=1)


class WebhookSubscriptionRead(ORMModel):
    id: UUID
    name: str
    target_url: str
    event_types: list[str]
    is_active: bool
    version: int


class WebhookSubscriptionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    target_url: HttpUrl | None = None
    secret: str | None = Field(default=None, max_length=255)
    event_types: list[str] | None = None
    is_active: bool | None = None


class IntegrationEventPublish(BaseModel):
    event_type: str = Field(min_length=1, max_length=128)
    payload: dict[str, object]
    headers: dict[str, object] = {}


class IntegrationOutboxRead(ORMModel):
    id: UUID
    event_type: str
    payload: dict[str, object]
    headers: dict[str, object]
    status: str
    attempts: int
    max_attempts: int
    next_attempt_at: datetime | None
    last_error: str | None
    processed_at: datetime | None

