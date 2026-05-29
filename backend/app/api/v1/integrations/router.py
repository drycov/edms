from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.integrations import (
    IntegrationEventPublish,
    IntegrationOutboxRead,
    WebhookSubscriptionCreate,
    WebhookSubscriptionRead,
    WebhookSubscriptionUpdate,
)
from app.application.services.integration_service import IntegrationService
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import Principal, require_roles

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.post(
    "/webhooks",
    response_model=WebhookSubscriptionRead,
    dependencies=[Depends(require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN))],
)
async def create_webhook_subscription(
    data: WebhookSubscriptionCreate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> WebhookSubscriptionRead:
    subscription = await IntegrationService(session).create_subscription(
        data,
        actor_id=UUID(principal.user_id),
    )
    return WebhookSubscriptionRead.model_validate(subscription)


@router.get("/webhooks", response_model=list[WebhookSubscriptionRead])
async def list_webhook_subscriptions(
    page: PageParams = Depends(),
    _: Principal = Depends(require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN)),
    session: AsyncSession = Depends(db_session),
) -> list[WebhookSubscriptionRead]:
    subscriptions = await IntegrationService(session).list_subscriptions(
        limit=page.limit,
        offset=page.offset,
    )
    return [WebhookSubscriptionRead.model_validate(item) for item in subscriptions]


@router.patch("/webhooks/{subscription_id}", response_model=WebhookSubscriptionRead)
async def update_webhook_subscription(
    subscription_id: UUID,
    data: WebhookSubscriptionUpdate,
    principal: Principal = Depends(
        require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN)
    ),
    session: AsyncSession = Depends(db_session),
) -> WebhookSubscriptionRead:
    subscription = await IntegrationService(session).update_subscription(
        subscription_id,
        data,
        actor_id=UUID(principal.user_id),
    )
    return WebhookSubscriptionRead.model_validate(subscription)


@router.post("/events", response_model=IntegrationOutboxRead)
async def publish_integration_event(
    data: IntegrationEventPublish,
    principal: Principal = Depends(
        require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN)
    ),
    session: AsyncSession = Depends(db_session),
) -> IntegrationOutboxRead:
    event = await IntegrationService(session).publish_event(
        data,
        actor_id=UUID(principal.user_id),
    )
    return IntegrationOutboxRead.model_validate(event)
