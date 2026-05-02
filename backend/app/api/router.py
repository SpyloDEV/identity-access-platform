from fastapi import APIRouter

from app.api.routes import (
    analytics,
    api_keys,
    applications,
    audit_logs,
    auth,
    oauth,
    organizations,
    permissions,
    roles,
    security,
    sessions,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(organizations.router)
api_router.include_router(applications.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(permissions.router)
api_router.include_router(sessions.router)
api_router.include_router(api_keys.router)
api_router.include_router(oauth.router)
api_router.include_router(security.router)
api_router.include_router(audit_logs.router)
api_router.include_router(analytics.router)
