from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.tasks import TaskCreate, TaskRead, TaskStatusUpdate
from app.application.services.task_service import TaskService
from app.domain.shared.enums import TaskStatus
from app.infrastructure.auth.rbac import Principal

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
async def list_tasks(
    page: PageParams = Depends(),
    status: TaskStatus | None = Query(default=None),
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[TaskRead]:
    tasks = await TaskService(session).list_for_user(
        UUID(principal.user_id),
        limit=page.limit,
        offset=page.offset,
        status=status,
    )
    return [TaskRead.model_validate(task) for task in tasks]


@router.post("", response_model=TaskRead)
async def create_task(
    data: TaskCreate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> TaskRead:
    task = await TaskService(session).create(data, actor_id=UUID(principal.user_id))
    return TaskRead.model_validate(task)


@router.patch("/{task_id}/status", response_model=TaskRead)
async def update_task_status(
    task_id: UUID,
    data: TaskStatusUpdate,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> TaskRead:
    task = await TaskService(session).update_status(
        task_id,
        actor_id=UUID(principal.user_id),
        status=data.status,
    )
    return TaskRead.model_validate(task)
