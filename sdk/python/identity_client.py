from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib import request


@dataclass(slots=True)
class IdentityClient:
    api_url: str
    api_key: str
    timeout_seconds: int = 3

    def verify_api_key(self) -> dict[str, Any]:
        return self._get("/api-keys")

    def get_current_user(self, access_token: str) -> dict[str, Any]:
        return self._get("/auth/me", bearer_token=access_token)

    def evaluate_policy(
        self,
        access_token: str,
        organization_id: str,
        action: str,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self._post(
            "/security/policies/evaluate",
            {
                "organization_id": organization_id,
                "action": action,
                "context": context or {},
            },
            bearer_token=access_token,
        )

    def check_permission(
        self,
        access_token: str,
        organization_id: str,
        permission: str,
    ) -> bool:
        result = self.evaluate_policy(
            access_token,
            organization_id,
            "permission:check",
            {"permission": permission},
        )
        return bool(result.get("allowed", False))

    def _get(self, path: str, bearer_token: str | None = None) -> dict[str, Any]:
        return self._request("GET", path, None, bearer_token)

    def _post(
        self,
        path: str,
        payload: dict[str, Any],
        bearer_token: str | None = None,
    ) -> dict[str, Any]:
        return self._request("POST", path, payload, bearer_token)

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None,
        bearer_token: str | None,
    ) -> dict[str, Any]:
        headers = {"Content-Type": "application/json", "X-API-Key": self.api_key}
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        http_request = request.Request(
            f"{self.api_url.rstrip('/')}{path}",
            data=json.dumps(payload).encode() if payload is not None else None,
            headers=headers,
            method=method,
        )
        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                return json.loads(response.read().decode())
        except Exception as exc:
            return {"available": False, "error": str(exc)}


if __name__ == "__main__":
    client = IdentityClient(
        api_url="http://localhost:8000/api/v1",
        api_key="iap_demo_secret_key",
    )
    print(client.verify_api_key())
