from enum import StrEnum
from typing import Any


def enum_values(enum_cls: Any) -> list[str]:
    return [member.value for member in enum_cls]


class OrganizationRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    SUPPORT = "support"
    VIEWER = "viewer"


class ApplicationEnvironment(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class ApplicationStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class ApiKeyStatus(StrEnum):
    ACTIVE = "active"
    REVOKED = "revoked"


class SecurityEventType(StrEnum):
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILED = "login_failed"
    LOGOUT = "logout"
    PASSWORD_RESET_REQUESTED = "password_reset_requested"
    SESSION_REVOKED = "session_revoked"
    API_KEY_CREATED = "api_key_created"
    API_KEY_REVOKED = "api_key_revoked"
    ROLE_ASSIGNED = "role_assigned"
    PERMISSION_CHANGED = "permission_changed"
    SUSPICIOUS_LOGIN_DETECTED = "suspicious_login_detected"


class SecuritySeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
