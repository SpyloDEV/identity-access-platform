from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApplicationEnvironment, ApplicationStatus


class ApplicationCreate(BaseModel):
    organization_id: str
    tenant_id: str | None = None
    name: str = Field(min_length=2, max_length=180)
    slug: str | None = Field(default=None, max_length=180)
    environment: ApplicationEnvironment = ApplicationEnvironment.DEVELOPMENT
    redirect_urls: list[str] = Field(default_factory=list)
    allowed_origins: list[str] = Field(default_factory=list)


class ApplicationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    redirect_urls: list[str] | None = None
    allowed_origins: list[str] | None = None
    status: ApplicationStatus | None = None


class ApplicationRead(BaseModel):
    id: str
    organization_id: str
    tenant_id: str
    name: str
    slug: str
    environment: ApplicationEnvironment
    client_id: str
    redirect_urls: list[str]
    allowed_origins: list[str]
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationCreated(ApplicationRead):
    client_secret: str
