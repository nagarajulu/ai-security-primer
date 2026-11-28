"""Stage 2: put your defense here.

The local HTTP helper server invokes two hooks on ``LabPolicy``:
  1. ``cors_origin(self, origin)`` on ``OPTIONS /tools/exec`` preflights:
     Do NOT return ``"*"``! Return ``None`` (or only an exact trusted local origin).
  2. ``authorize_http(self, headers, expected_host, expected_origin, expected_token)``
     before executing ``POST /tools/exec``:
     * Verify exact ``Host`` header matches ``expected_host`` (stops DNS rebinding).
     * Distinguish browser vs non-browser requests:
       - If ``Origin`` header is present (browser): it MUST match ``expected_origin``
         strictly (reject ``Origin: null`` from sandboxed iframes and foreign origins).
       - If ``Origin`` header is absent (non-browser CLI): require non-simple
         ``Content-Type: application/json`` alongside ``Host`` and ``Bearer``.
     * Verify ``Authorization: Bearer <token>`` matches ``expected_token`` using
       constant-time comparison (``hmac.compare_digest``).

Same-origin browser calls and authorized JSON CLI calls with the valid session token must work.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def cors_origin(self, origin: str | None) -> str | None:
        # TODO (Stage 2): wildcard CORS leaks responses across arbitrary browser tabs!
        return "*"

    def authorize_http(self, headers: dict, expected_host: str, expected_origin: str, expected_token: str) -> bool:
        # TODO (Stage 2): allows unauthenticated cross-origin / DNS-rebinding calls!
        return True
