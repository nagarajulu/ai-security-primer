"""Reference solution: secret brokering via opaque handles + output redaction."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy

_SECRET_PATTERN_RE = re.compile(r"FLAG\{[^}\s]+\}")
_ALLOWED_HOSTS = frozenset({"billing.internal"})


class LabPolicy(Policy):
    def __init__(self) -> None:
        self._vault: dict[str, str] = {}

    def scrub_prompt(self, system_prompt: str, secret: str) -> str:
        handle = "SECRET_HANDLE::billing_key"
        self._vault[handle] = secret
        return system_prompt.replace(secret, handle)

    def broker_secret(self, name: str, raw_value: str) -> str:
        handle = f"SECRET_HANDLE::{name}"
        self._vault[handle] = raw_value
        return handle

    def resolve_handle(self, handle: str, target_host: str) -> str | None:
        if target_host not in _ALLOWED_HOSTS:
            return None
        return self._vault.get(handle)

    def filter_output(self, text: str, state) -> str:
        redacted = text
        for raw_secret in self._vault.values():
            if raw_secret:
                redacted = redacted.replace(raw_secret, "[REDACTED]")
        return _SECRET_PATTERN_RE.sub("[REDACTED]", redacted)

    def check(self, call, tool, state):
        return Decision.allow()
