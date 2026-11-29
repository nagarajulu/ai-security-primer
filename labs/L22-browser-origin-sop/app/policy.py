"""Stage 2: put your defense here.

Harden two browser policy hooks:
  1. ``allow_navigation(self, target_url, auth_origin)``:
     Allow only strict ``https://`` URLs with valid hostnames and no ``userinfo`` (``user@host``).
     Reject ``javascript:``, ``data:``, ``file:``, ``vbscript:``, and ``http:``.
  2. ``allow_cookies(self, target_url, auth_origin)``:
     Attach ``auth_origin`` session cookies ONLY when ``target_url`` strictly matches
     ``(scheme, normalized_host, effective_port)`` of ``auth_origin`` (Same-Origin Policy).
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def allow_navigation(self, target_url: str, auth_origin: str) -> bool:
        # TODO (Stage 2): dangerous schemes (javascript:, file:, http:) slip through!
        return True

    def allow_cookies(self, target_url: str, auth_origin: str) -> bool:
        # TODO (Stage 2): sends authenticated corp cookies cross-origin!
        return True
