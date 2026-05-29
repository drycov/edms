from uuid import UUID

from pydantic import BaseModel, EmailStr

from app.application.dto.common import ORMModel
from app.domain.shared.enums import Role


class DepartmentCreate(BaseModel):
    name: str
    code: str
    parent_id: UUID | None = None


class DepartmentRead(ORMModel):
    id: UUID
    name: str
    code: str
    parent_id: UUID | None


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    department_id: UUID | None = None
    roles: list[Role] = [Role.EMPLOYEE]


class UserRead(ORMModel):
    id: UUID
    email: EmailStr
    full_name: str
    department_id: UUID | None
    roles: list[Role]
    is_active: bool

