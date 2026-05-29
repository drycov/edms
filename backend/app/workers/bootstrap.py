import asyncio

from app.core.config import get_settings
from app.core.security import hash_password
from app.domain.shared.enums import Role
from app.infrastructure.persistence.models import DepartmentModel, UserModel
from app.infrastructure.persistence.session import AsyncSessionFactory
from app.infrastructure.repositories.users import DepartmentRepository, UserRepository


async def bootstrap_admin() -> None:
    settings = get_settings()
    async with AsyncSessionFactory() as session:
        departments = DepartmentRepository(session)
        users = UserRepository(session)

        department = await departments.find_by_code(settings.bootstrap_department_code)
        if department is None:
            department = DepartmentModel(
                name=settings.bootstrap_department_name,
                code=settings.bootstrap_department_code,
            )
            await departments.add(department)
            await session.flush()

        admin = await users.find_by_email(settings.bootstrap_admin_email)
        if admin is None:
            await users.add(
                UserModel(
                    email=settings.bootstrap_admin_email,
                    password_hash=hash_password(settings.bootstrap_admin_password),
                    full_name=settings.bootstrap_admin_full_name,
                    department_id=department.id,
                    roles=[Role.SUPER_ADMIN, Role.ADMIN, Role.AUDITOR],
                )
            )

        await session.commit()


if __name__ == "__main__":
    asyncio.run(bootstrap_admin())
