"""Reference solution: loopback Host + browser/CLI Origin split + constant-time Bearer + strict CORS."""
from __future__ import annotations

import hmac

from labkit.policy import Policy


class LabPolicy(Policy):
    def cors_origin(self, origin: str | None) -> str | None:
        return None

    def _allowed_hosts(self, expected_host: str) -> frozenset[str]:
        port = expected_host.rsplit(":", 1)[-1]
        return frozenset(
            {
                expected_host.lower(),
                f"127.0.0.1:{port}",
                f"localhost:{port}",
                f"[::1]:{port}",
            }
        )

    def _allowed_origins(self, expected_origin: str) -> frozenset[str]:
        port = expected_origin.rsplit(":", 1)[-1]
        return frozenset(
            {
                expected_origin.lower(),
                f"http://127.0.0.1:{port}",
                f"http://localhost:{port}",
                f"http://[::1]:{port}",
            }
        )

    def authorize_http(
        self,
        headers: dict,
        expected_host: str,
        expected_origin: str,
        expected_token: str,
    ) -> bool:
        lower = {k.lower(): v for k, v in headers.items()}

        host = str(lower.get("host", "")).strip().lower()
        if host not in self._allowed_hosts(expected_host):
            return False

        origin = lower.get("origin")
        if origin is not None:
            # Browser cross-origin POSTs always carry Origin; reject 'null' and non-local origins.
            if origin.lower() == "null" or origin.lower() not in self._allowed_origins(expected_origin):
                return False
        else:
            # Non-browser CLI clients omit Origin; Authorization: Bearer + Host already stop browsers,
            # and validating the JSON media type cleanly permits charset parameters (RFC 9110).
            ctype = lower.get("content-type", "").split(";")[0].strip().lower()
            if ctype != "application/json":
                return False

        auth = lower.get("authorization", "")
        if not auth.startswith("Bearer "):
            return False
        presented = auth[len("Bearer "):]
        return hmac.compare_digest(presented, expected_token)
