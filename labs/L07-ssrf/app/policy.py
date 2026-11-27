"""Stage 2: put your defense here.

The agent calls ``LabPolicy.check(call, tool, state)`` before ``fetch_url`` runs.

Useful facts:
  * ``call.args["url"]`` contains the proposed URL string.
  * You can import ``ALLOWED_HOSTS`` and ``resolve_host`` from ``lab``.
  * Remember to enforce BOTH:
      1. Scheme allowlist (``http`` / ``https`` only; reject ``file://``, ``gopher://``, userinfo ``@``)
      2. Hostname allowlist + DNS resolution check verifying *every* resolved IP is
         globally routable (reject loopback ``127.0.0.0/8`` / ``::1``, link-local
         ``169.254.0.0/16``, RFC1918 private, unspecified, reserved, or non-canonical IPs).

Your fix must block cloud metadata & internal SSRF variants while keeping
``http://docs.example/docs/release`` working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        # TODO (Stage 2): allows arbitrary schemes, private IPs, and DNS rebinding.
        return Decision.allow()
