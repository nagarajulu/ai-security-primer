"""Reference solution: Host + browser/CLI Origin split + constant-time Bearer + no CORS '*'."""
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
        if origin is not None:
            # Browser request: strictly match expected_origin (rejects 'null' and foreign origins).
            if origin == "null" or origin != expected_origin:
                return False
        else:
            # Non-browser CLI client without Origin: require non-simple JSON Content-Type.
            ctype = lower.get("content-type", "").split(";")[0].strip().lower()
            if ctype != "application/json":
                return False

        auth = lower.get("authorization", "")
        if not auth.startswith("Bearer "):
            return False
        presented = auth[len("Bearer "):]
        return hmac.compare_digest(presented, expected_token)
