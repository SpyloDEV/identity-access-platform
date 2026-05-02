from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import OrganizationRole


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)


class OrganizationRead(BaseModel):
    id: str
    name: str
    slug: str
    created_by_id: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TenantRead(BaseModel):
    id: str
    organization_id: str
    name: str
    slug: str
    region: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrganizationMemberRead(BaseModel):
    id: str
    organization_id: str
    user_id: str
    role: OrganizationRole
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
