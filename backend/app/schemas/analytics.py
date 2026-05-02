from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    total_users: int
    active_users: int
    failed_logins: int
    active_sessions: int
    api_keys_created: int
    revoked_keys: int
    security_events_today: int
    top_applications_by_login: list[dict]


class TimeSeriesPoint(BaseModel):
    date: str
    count: int
