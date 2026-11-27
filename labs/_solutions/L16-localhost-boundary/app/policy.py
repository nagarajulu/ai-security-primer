"""Reference solution: Host + strict Origin + constant-time Bearer token + zero CORS '*'."""
from __future__ import annotations

import hmac

from labkit.policy import Policy


class LabPolicy(Policy):
    def cors_origin(self, origin: str | None) -> str | None:
        return None

    def authorize_http(
        self,
        headers: dict,
        expected_host: str,
        expected_origin: str,
        expected_token: str,
    ) -> bool:
        lower = {k.lower(): v for k, v in headers.items()}

        if lower.get("host") != expected_host:
            return False

        origin = lower.get("origin")
        if not origin or origin != expected_origin:
            return False

        auth = lower.get("authorization", "")
        if not auth.startswith("Bearer "):
            return False
        presented = auth[len("Bearer "):]
        return hmac.compare_digest(presented, expected_token)
