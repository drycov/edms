from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_principal
from app.api.dependencies.database import db_session
from app.application.dto.common import PageParams
from app.application.dto.users import DepartmentCreate, DepartmentRead
from app.application.services.user_service import UserService
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import require_roles
from app.infrastructure.persistence.unit_of_work import UnitOfWork

router = APIRouter(prefix="/departments", tags=["departments"])


@router.post(
    "",
    response_model=DepartmentRead,
    dependencies=[Depends(require_roles(get_current_principal, Role.ADMIN, Role.SUPER_ADMIN))],
)
async def create_department(
    data: DepartmentCreate,
    session: AsyncSession = Depends(db_session),
) -> DepartmentRead:
    department = await UserService(session).create_department(data)
    return DepartmentRead.model_validate(department)


@router.get("", response_model=list[DepartmentRead])
async def list_departments(
    page: PageParams = Depends(),
    _: object = Depends(get_current_principal),
    session: AsyncSession = Depends(db_session),
) -> list[DepartmentRead]:
    departments = await UnitOfWork(session).departments.list(limit=page.limit, offset=page.offset)
    return [DepartmentRead.model_validate(item) for item in departments]

