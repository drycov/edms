from datetime import UTC, datetime
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import Response

from app.api.v1.router import api_router
from app.application.dto.common import HealthResponse
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.middleware.request_context import RequestContextMiddleware
from app.infrastructure.observability.metrics import (
    REQUEST_COUNT,
    REQUEST_LATENCY,
)
from app.infrastructure.observability.metrics import (
    router as metrics_router,
)

settings = get_settings()
configure_logging()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)
app.include_router(metrics_router)


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
    start = perf_counter()
    response = await call_next(request)
    path = request.scope.get("route").path if request.scope.get("route") else request.url.path
    REQUEST_LATENCY.labels(request.method, path).observe(perf_counter() - start)
    REQUEST_COUNT.labels(request.method, path, str(response.status_code)).inc()
    return response


@app.get("/health/live", response_model=HealthResponse, tags=["health"])
async def liveness() -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name, timestamp=datetime.now(tz=UTC))


@app.get("/health/ready", response_model=HealthResponse, tags=["health"])
async def readiness() -> HealthResponse:
    return HealthResponse(status="ready", service=settings.app_name, timestamp=datetime.now(tz=UTC))
