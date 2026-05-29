from datetime import timedelta
from io import BytesIO

from minio import Minio
from starlette.concurrency import run_in_threadpool

from app.core.config import Settings


class S3DocumentStorage:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )

    def ensure_bucket(self) -> None:
        if not self.client.bucket_exists(self.settings.minio_bucket_documents):
            self.client.make_bucket(self.settings.minio_bucket_documents)

    def presigned_get_url(self, object_key: str, expires: timedelta = timedelta(minutes=15)) -> str:
        return self.client.presigned_get_object(
            self.settings.minio_bucket_documents,
            object_key,
            expires=expires,
        )

    async def upload_bytes(
        self,
        *,
        object_key: str,
        data: bytes,
        content_type: str,
    ) -> None:
        self.ensure_bucket()
        stream = BytesIO(data)
        await run_in_threadpool(
            self.client.put_object,
            self.settings.minio_bucket_documents,
            object_key,
            stream,
            len(data),
            content_type=content_type,
        )

    async def async_presigned_get_url(
        self,
        object_key: str,
        expires: timedelta = timedelta(minutes=15),
    ) -> str:
        return await run_in_threadpool(self.presigned_get_url, object_key, expires)
