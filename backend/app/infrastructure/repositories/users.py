from sqlalchemy import select

from app.infrastructure.persistence.models import DepartmentModel, UserModel
from app.infrastructure.repositories.base import SQLAlchemyRepository


class UserRepository(SQLAlchemyRepository[UserModel]):
    model = UserModel

    async def find_by_email(self, email: str) -> UserModel | None:
        result = await self.session.execute(select(UserModel).where(UserModel.email == email))
        return result.scalar_one_or_none()


class DepartmentRepository(SQLAlchemyRepository[DepartmentModel]):
    model = DepartmentModel

    async def find_by_code(self, code: str) -> DepartmentModel | None:
        result = await self.session.execute(
            select(DepartmentModel).where(DepartmentModel.code == code)
        )
        return result.scalar_one_or_none()
