from collections.abc import Callable, Iterable

from fastapi import Depends

from app.core.exceptions.http import ForbiddenError
from app.domain.shared.enums import Role


class Principal:
    def __init__(self, user_id: str, roles: list[Role]) -> None:
        self.user_id = user_id
        self.roles = roles

    def has_any_role(self, roles: Iterable[Role]) -> bool:
        allowed = set(roles)
        return Role.SUPER_ADMIN in self.roles or any(role in allowed for role in self.roles)


def require_roles(
    current_principal_dependency: Callable[..., Principal],
    *roles: Role,
):
    async def dependency(principal: Principal = Depends(current_principal_dependency)) -> Principal:
        if not principal.has_any_role(roles):
            raise ForbiddenError()
        return principal

    return dependency
