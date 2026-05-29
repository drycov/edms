from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.users import DepartmentCreate, UserCreate
from app.core.security import hash_password
from app.infrastructure.persistence.models import DepartmentModel, UserModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)

    async def create_user(self, data: UserCreate) -> UserModel:
        user = UserModel(
            email=data.email,
            password_hash=hash_password(data.password),
            full_name=data.full_name,
            department_id=data.department_id,
            roles=data.roles,
        )
        await self.uow.users.add(user)
        await self.uow.commit()
        return user

    async def create_department(self, data: DepartmentCreate) -> DepartmentModel:
        department = DepartmentModel(name=data.name, code=data.code, parent_id=data.parent_id)
        await self.uow.departments.add(department)
        await self.uow.commit()
        return department

