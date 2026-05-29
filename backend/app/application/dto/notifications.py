from datetime import datetime
from uuid import UUID

from app.application.dto.common import ORMModel


class NotificationRead(ORMModel):
    id: UUID
    recipient_id: UUID
    channel: str
    subject: str
    payload: dict[str, object]
    delivered_at: datetime | None
    read_at: datetime | None
    created_at: datetime

