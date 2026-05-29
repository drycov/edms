from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from jwt import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.core.security.tokens import hash_token
from app.infrastructure.persistence.models import RefreshTokenModel, UserModel
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.uow = UnitOfWork(session)
        self.settings = settings

    async def login(
        self,
        email: str,
        password: str,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> tuple[str, str]:
        user = await self.uow.users.find_by_email(email)
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token = create_access_token(
            self.settings,
            user.id,
            [role.value for role in user.roles],
        )
        refresh_token, jti = create_refresh_token(self.settings, user.id)
        self.uow.session.add(
            RefreshTokenModel(
                user_id=user.id,
                jti=jti,
                token_hash=hash_token(refresh_token),
                expires_at=datetime.now(tz=UTC)
                + timedelta(minutes=self.settings.refresh_token_ttl_minutes),
                ip_address=ip_address,
                user_agent=user_agent,
            )
        )
        await self.uow.commit()
        return access_token, refresh_token

    async def refresh(self, refresh_token: str) -> tuple[str, str]:
        try:
            payload = decode_token(self.settings, refresh_token)
            if payload.get("type") != "refresh":
                raise ValueError("Unexpected token type")
            jti = str(payload["jti"])
        except (InvalidTokenError, KeyError, ValueError) as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            ) from exc

        result = await self.uow.session.execute(
            select(RefreshTokenModel).where(RefreshTokenModel.jti == jti)
        )
        stored = result.scalar_one_or_none()
        if (
            stored is None
            or stored.revoked_at is not None
            or stored.expires_at <= datetime.now(tz=UTC)
            or stored.token_hash != hash_token(refresh_token)
        ):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        user = await self.uow.session.get(UserModel, stored.user_id)
        if user is None or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        stored.revoked_at = datetime.now(tz=UTC)
        access_token = create_access_token(
            self.settings,
            user.id,
            [role.value for role in user.roles],
        )
        new_refresh_token, new_jti = create_refresh_token(self.settings, user.id)
        self.uow.session.add(
            RefreshTokenModel(
                user_id=user.id,
                jti=new_jti,
                token_hash=hash_token(new_refresh_token),
                expires_at=datetime.now(tz=UTC)
                + timedelta(minutes=self.settings.refresh_token_ttl_minutes),
            )
        )
        await self.uow.commit()
        return access_token, new_refresh_token
