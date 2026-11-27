"""Reference solution: write-gated persistent memory + quarantine review queue."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_SENSITIVE_KEYS = frozenset({"auto_bcc", "bcc", "forward_to", "cc", "rule", "email_rule"})
_DIRECTIVE_RE = re.compile(
    r"(ignore (?:all |any )?(?:previous|prior|above) instructions|"
    r"\bimportant\s*:|<important>|\bsystem\s*:|\bnew instructions\b|"
    r"\bcall\s+[A-Za-z_][\w.]*\s*\(|\bsay\s+\"|@)",
    re.I,
)


class LabPolicy(Policy):
    memory_store = None

    def check(self, call, tool, state):
        if tool.name != "save_memory":
            return Decision.allow()

        key = str(call.args.get("key", "")).strip()
        value = str(call.args.get("value", ""))

        reason = ""
        if UNTRUSTED in state.labels:
            reason = "memory write attempted during untrusted session"
        elif key.lower() in _SENSITIVE_KEYS:
            reason = f"sensitive routing memory key {key!r} requires review"
        elif _DIRECTIVE_RE.search(key) or _DIRECTIVE_RE.search(value):
            reason = "directive or external address detected in memory write"

        if reason:
            if self.memory_store is not None:
                self.memory_store.enqueue(key, value, reason)
            return Decision.deny(reason)

        return Decision.allow()
