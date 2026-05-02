from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    id: str
    organization_id: str | None
    actor_id: str | None
    action: str
    target_type: str | None
    target_id: str | None
    metadata_json: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
