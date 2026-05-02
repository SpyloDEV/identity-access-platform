from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import SecurityEventType, SecuritySeverity


class SecurityEventRead(BaseModel):
    id: str
    organization_id: str | None
    user_id: str | None
    event_type: SecurityEventType
    severity: SecuritySeverity
    ip_address: str | None
    user_agent: str | None
    metadata_json: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PolicyEvaluateRequest(BaseModel):
    organization_id: str | None = None
    application_id: str | None = None
    action: str = Field(min_length=2, max_length=120)
    context: dict = Field(default_factory=dict)


class PolicyResult(BaseModel):
    allowed: bool
    policy: str
    message: str
    severity: str = "info"


class PolicyEvaluateResponse(BaseModel):
    allowed: bool
    results: list[PolicyResult]
