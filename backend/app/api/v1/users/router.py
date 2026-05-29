from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.users import UserCreate, UserRead
from app.application.services.user_service import UserService
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import Principal, require_roles
from app.infrastructure.persistence.unit_of_work import UnitOfWork

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserRead,
    dependencies=[Depends(require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN))],
)
async def create_user(data: UserCreate, session: AsyncSession = Depends(db_session)) -> UserRead:
    user = await UserService(session).create_user(data)
    return UserRead.model_validate(user)


@router.get("", response_model=list[UserRead])
async def list_users(
    page: PageParams = Depends(),
    _: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[UserRead]:
    users = await UnitOfWork(session).users.list(limit=page.limit, offset=page.offset)
    return [UserRead.model_validate(user) for user in users]

