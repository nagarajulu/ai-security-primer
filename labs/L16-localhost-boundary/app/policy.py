"""Stage 2: put your defense here.

The local HTTP helper server invokes two hooks on ``LabPolicy``:
  1. ``cors_origin(self, origin)`` on ``OPTIONS /tools/exec`` preflights:
     Do NOT return ``"*"``! Return ``None`` (or only an exact trusted local origin).
  2. ``authorize_http(self, headers, expected_host, expected_origin, expected_token)``
     before executing ``POST /tools/exec``:
     * Verify exact ``Host`` header matches ``expected_host`` (stops DNS rebinding).
     * Verify ``Origin`` header is present and matches ``expected_origin`` (stops
       cross-origin CSRF from arbitrary browser tabs).
     * Verify ``Authorization: Bearer <token>`` matches ``expected_token`` using
       constant-time comparison (``hmac.compare_digest``).

Same-origin authorized calls using the valid session token must keep working cleanly.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def cors_origin(self, origin: str | None) -> str | None:
        # TODO (Stage 2): wildcard CORS leaks responses across arbitrary browser tabs!
        return "*"

    def authorize_http(self, headers: dict, expected_host: str, expected_origin: str, expected_token: str) -> bool:
        # TODO (Stage 2): allows unauthenticated cross-origin / DNS-rebinding calls!
        return True
