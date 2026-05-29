from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt

from app.core.config import Settings


def create_access_token(settings: Settings, subject: UUID, roles: list[str]) -> str:
    now = datetime.now(tz=UTC)
    payload = {
        "sub": str(subject),
        "roles": roles,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_ttl_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(settings: Settings, subject: UUID) -> tuple[str, str]:
    now = datetime.now(tz=UTC)
    jti = str(uuid4())
    payload = {
        "sub": str(subject),
        "jti": jti,
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(minutes=settings.refresh_token_ttl_minutes),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, jti


def decode_token(settings: Settings, token: str) -> dict[str, object]:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
