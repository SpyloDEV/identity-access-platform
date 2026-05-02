from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SessionRead(BaseModel):
    id: str
    user_id: str
    device_name: str | None
    ip_address: str | None
    user_agent: str | None
    country: str | None
    last_seen_at: datetime
    expires_at: datetime
    revoked_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
