from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl, Field, PostgresDsn, RedisDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Enterprise DMS"
    environment: Literal["local", "dev", "stage", "prod"] = "local"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False

    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "dms"
    postgres_user: str = "dms"
    postgres_password: str = "dms"

    redis_url: RedisDsn = Field(default="redis://redis:6379/0")
    nats_url: str = "nats://nats:4222"

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_minutes: int = 60 * 24 * 14

    bootstrap_admin_email: str = "admin@example.com"
    bootstrap_admin_password: str = "ChangeMe123!"
    bootstrap_admin_full_name: str = "System Administrator"
    bootstrap_department_code: str = "HQ"
    bootstrap_department_name: str = "Headquarters"

    minio_endpoint: str = "minio:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_secure: bool = False
    minio_bucket_documents: str = "documents"

    cors_origins: list[AnyHttpUrl | str] = ["http://localhost:5173", "http://localhost:8080"]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            # Pydantic appends "/" for the path part itself, so passing "dms"
            # avoids generating "//dms" (which asyncpg interprets as "/dms").
            path=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
