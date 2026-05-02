from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApiKeyStatus


class ApiKeyCreate(BaseModel):
    organization_id: str
    tenant_id: str | None = None
    application_id: str | None = None
    name: str = Field(min_length=2, max_length=180)
    scopes: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)


class ApiKeyRead(BaseModel):
    id: str
    organization_id: str
    tenant_id: str | None
    application_id: str | None
    name: str
    key_prefix: str
    scopes: list[str]
    permissions: list[str]
    status: ApiKeyStatus
    last_used_at: datetime | None
    revoked_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApiKeyCreated(ApiKeyRead):
    secret: str
