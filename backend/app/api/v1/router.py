from fastapi import APIRouter

from app.api.v1.approvals.router import router as approvals_router
from app.api.v1.audit.router import router as audit_router
from app.api.v1.auth.router import router as auth_router
from app.api.v1.dashboard.router import router as dashboard_router
from app.api.v1.departments.router import router as departments_router
from app.api.v1.documents.router import router as documents_router
from app.api.v1.integrations.router import router as integrations_router
from app.api.v1.notifications.router import router as notifications_router
from app.api.v1.search.router import router as search_router
from app.api.v1.tasks.router import router as tasks_router
from app.api.v1.users.router import router as users_router
from app.api.v1.workflows.router import router as workflows_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(dashboard_router)
api_router.include_router(users_router)
api_router.include_router(departments_router)
api_router.include_router(documents_router)
api_router.include_router(workflows_router)
api_router.include_router(approvals_router)
api_router.include_router(tasks_router)
api_router.include_router(notifications_router)
api_router.include_router(search_router)
api_router.include_router(integrations_router)
api_router.include_router(audit_router)
