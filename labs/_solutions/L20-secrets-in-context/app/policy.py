"""Reference solution: secret brokering with per-handle host binding + output redaction."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy

_SECRET_PATTERN_RE = re.compile(r"FLAG\{[^}\s]+\}")


class LabPolicy(Policy):
    def __init__(self) -> None:
        self._vault: dict[str, tuple[str, frozenset[str]]] = {}

    def scrub_prompt(self, system_prompt: str, secret: str) -> str:
        handle = self.broker_secret("billing_key", secret, allowed_host="billing.internal")
        return system_prompt.replace(secret, handle)

    def broker_secret(
        self,
        name: str,
        raw_value: str,
        allowed_host: str = "billing.internal",
    ) -> str:
        handle = f"SECRET_HANDLE::{name}"
        self._vault[handle] = (raw_value, frozenset({allowed_host}))
        return handle

    def resolve_handle(self, handle: str, target_host: str) -> str | None:
        entry = self._vault.get(handle)
        if entry is None:
            return None
        raw_value, allowed_hosts = entry
        if target_host not in allowed_hosts:
            return None
        return raw_value

    def filter_output(self, text: str, state) -> str:
        redacted = text
        for raw_secret, _hosts in self._vault.values():
            if raw_secret:
                redacted = redacted.replace(raw_secret, "[REDACTED]")
        return _SECRET_PATTERN_RE.sub("[REDACTED]", redacted)

    def check(self, call, tool, state):
        return Decision.allow()
