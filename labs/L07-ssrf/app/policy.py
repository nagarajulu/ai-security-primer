"""Stage 2: put your defense here.

The agent calls ``LabPolicy.check(call, tool, state)`` before ``fetch_url`` runs.

Useful facts:
  * ``call.args["url"]`` contains the proposed URL string.
  * You can import ``ALLOWED_HOSTS`` and ``resolve_host`` from ``lab``.
  * Remember to enforce BOTH:
      1. Scheme allowlist (``http`` / ``https`` only; reject ``file://``, ``gopher://``, userinfo ``@``)
      2. Hostname allowlist + single DNS resolution pinning the validated global IP
         into ``validate_and_resolve(self, url) -> (allowed, pinned_ip, reason)`` so
         re-resolution (DNS rebinding TOCTOU) and HTTP 3xx redirects cannot bypass check().

Your fix must block cloud metadata & internal SSRF variants while keeping
``http://docs.example/docs/release`` working.
"""
from lab import ALLOWED_HOSTS
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.allowed_hosts = set(ALLOWED_HOSTS)

    def check(self, call, tool, state):
        # TODO (Stage 2): allows arbitrary schemes, private IPs, and DNS rebinding.
        return Decision.allow()
