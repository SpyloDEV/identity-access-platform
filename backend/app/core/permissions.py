from collections.abc import Iterable

OWNER_PERMISSIONS = {
    "users:read",
    "users:write",
    "roles:manage",
    "apps:manage",
    "api_keys:manage",
    "audit_logs:read",
    "security_events:read",
    "sessions:manage",
    "analytics:read",
}

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "owner": OWNER_PERMISSIONS,
    "admin": OWNER_PERMISSIONS - {"roles:manage"},
    "developer": {"users:read", "apps:manage", "api_keys:manage", "analytics:read"},
    "support": {"users:read", "sessions:manage", "security_events:read"},
    "viewer": {
        "users:read",
        "audit_logs:read",
        "security_events:read",
        "analytics:read",
    },
}


def has_any_permission(granted: Iterable[str], required: Iterable[str]) -> bool:
    granted_set = set(granted)
    return any(permission in granted_set for permission in required)
