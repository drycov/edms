from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from app.core.config import Settings, get_settings
from app.core.security import decode_token
from app.domain.shared.enums import Role
from app.infrastructure.auth.rbac import Principal

bearer_scheme = HTTPBearer(auto_error=True)


async def get_current_principal(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> Principal:
    try:
        payload = decode_token(settings, credentials.credentials)
        subject = UUID(str(payload["sub"]))
        roles = [Role(role) for role in payload.get("roles", [])]
    except (InvalidTokenError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    return Principal(user_id=str(subject), roles=roles)

