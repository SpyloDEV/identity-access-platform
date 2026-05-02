from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import install_exception_handlers
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        summary="Identity and access management API for tenants, apps, RBAC, sessions, API keys, OAuth mock flows, audit logs, and security monitoring.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        openapi_tags=[
            {
                "name": "Authentication",
                "description": "JWT auth, refresh tokens, logout, password reset, and email verification.",
            },
            {
                "name": "Organizations",
                "description": "Organizations, tenants, and tenant isolation.",
            },
            {
                "name": "Applications",
                "description": "Registered apps with OAuth client metadata.",
            },
            {"name": "Users", "description": "User lifecycle and team visibility."},
            {"name": "Roles", "description": "RBAC roles and permission assignment."},
            {"name": "Permissions", "description": "Platform permission catalog."},
            {"name": "Sessions", "description": "Session inventory and revocation."},
            {
                "name": "API Keys",
                "description": "Hashed API keys with scopes, rotation, and revocation.",
            },
            {
                "name": "OAuth Mock",
                "description": "Authorization-code style mock provider.",
            },
            {
                "name": "Security",
                "description": "Security events and access policy evaluation.",
            },
            {"name": "Audit Logs", "description": "Administrative activity trail."},
            {"name": "Analytics", "description": "Identity and access metrics."},
        ],
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.backend_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/health", tags=["Health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    return app


app = create_app()
