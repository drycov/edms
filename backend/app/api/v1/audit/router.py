from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import require_roles
from app.infrastructure.persistence.models import AuditLogModel

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get(
    "",
    dependencies=[Depends(require_roles(get_current_principal, Role.AUDITOR, Role.ADMIN))],
)
async def list_audit_logs(
    page: PageParams = Depends(),
    session: AsyncSession = Depends(db_session),
) -> list[dict[str, object]]:
    result = await session.execute(
        select(AuditLogModel).order_by(AuditLogModel.created_at.desc()).limit(page.limit).offset(page.offset)
    )
    rows = result.scalars().all()
    return [
        {
            "id": str(row.id),
            "created_at": row.created_at.isoformat(),
            "actor_id": str(row.actor_id) if isinstance(row.actor_id, UUID) else None,
            "action": row.action,
            "entity_type": row.entity_type,
            "entity_id": str(row.entity_id) if isinstance(row.entity_id, UUID) else None,
            "old_value": row.old_value,
            "new_value": row.new_value,
            "correlation_id": row.correlation_id,
        }
        for row in rows
    ]
