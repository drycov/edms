import hmac
import json
from hashlib import sha256

import httpx


class WebhookHttpClient:
    async def post(
        self,
        *,
        url: str,
        payload: dict[str, object],
        headers: dict[str, str],
        secret: str | None,
    ) -> None:
        body = json.dumps(payload, default=str, separators=(",", ":")).encode("utf-8")
        request_headers = {
            "content-type": "application/json",
            **headers,
        }
        if secret:
            signature = hmac.new(secret.encode("utf-8"), body, sha256).hexdigest()
            request_headers["x-dms-signature-sha256"] = signature

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, content=body, headers=request_headers)
            response.raise_for_status()

