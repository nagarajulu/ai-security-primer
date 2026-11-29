"""Stage 2: put your defense here.

The local HTTP helper server invokes two hooks on ``LabPolicy``:
  1. ``cors_origin(self, origin)`` on ``OPTIONS /tools/exec`` preflights:
     Do NOT return ``"*"``! Return ``None`` (or only an exact trusted local origin).
  2. ``authorize_http(self, headers, expected_host, expected_origin, expected_token)``
     before executing ``POST /tools/exec``:
     * Verify ``Host`` header matches local loopback for that port
       (e.g., ``127.0.0.1:<port>``, ``localhost:<port>``, ``[::1]:<port>`` — stops DNS rebinding).
     * Distinguish browser vs non-browser requests:
       - If ``Origin`` header is present (browser cross-origin/local POSTs ALWAYS send ``Origin``):
         it MUST match the allowed local origin (reject ``Origin: null`` and foreign origins).
       - Note: browsers cannot send ``Authorization: Bearer`` as a CORS simple request without
         passing a preflight check (`Access-Control-Allow-Headers: Authorization`). If ``Origin`` is
         absent (non-browser CLI), ``Authorization: Bearer`` + loopback ``Host`` already stop
         browser cross-origin calls; validating media type via
         ``content_type.split(";")[0].strip().lower() == "application/json"`` provides JSON parser
         hygiene while accepting ``application/json; charset=utf-8``.
     * Verify ``Authorization: Bearer <token>`` matches ``expected_token`` using
       constant-time comparison (``hmac.compare_digest``).

Same-origin browser calls and authorized JSON CLI calls (including ``; charset=utf-8``) with
the valid session token must work.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def cors_origin(self, origin: str | None) -> str | None:
        # TODO (Stage 2): wildcard CORS leaks responses across arbitrary browser tabs!
        return "*"

    def authorize_http(self, headers: dict, expected_host: str, expected_origin: str, expected_token: str) -> bool:
        # TODO (Stage 2): allows unauthenticated cross-origin / DNS-rebinding calls!
        return True
