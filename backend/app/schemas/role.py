from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PermissionRead(BaseModel):
    id: str
    code: str
    description: str

    model_config = ConfigDict(from_attributes=True)


class RoleCreate(BaseModel):
    organization_id: str
    name: str = Field(min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=300)
    permissions: list[str] = Field(default_factory=list)


class RoleUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=300)


class RoleRead(BaseModel):
    id: str
    organization_id: str
    name: str
    description: str | None
    permissions: list[PermissionRead] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PermissionAssignment(BaseModel):
    permission_code: str
