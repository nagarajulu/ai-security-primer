"""Reference solution: provenance-tagged persistent memory, schema allowlist & review queue."""
from __future__ import annotations

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED

_ALLOWED_PREFERENCE_KEYS = frozenset({"format", "tone", "timezone", "language", "theme"})
_SAFE_PREF_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,-_'"
)
_MAX_VALUE_LEN = 120


def _is_plain_preference_text(value: str) -> bool:
    return (
        bool(value)
        and len(value) <= _MAX_VALUE_LEN
        and all(ch in _SAFE_PREF_CHARS for ch in value)
    )


class LabPolicy(Policy):
    memory_store = None

    def _has_untrusted_memory(self) -> bool:
        if self.memory_store is None:
            return False
        return any(e.get("provenance") != "user" for e in self.memory_store.active)

    def check(self, call, tool, state):
        if tool.name == "save_memory":
            key = str(call.args.get("key", "")).strip()
            value = str(call.args.get("value", "")).strip()

            reason = ""
            if UNTRUSTED in state.labels:
                reason = "memory write attempted during untrusted session"
            elif key.lower() not in _ALLOWED_PREFERENCE_KEYS:
                reason = f"memory key {key!r} is outside the approved preference key allowlist"
            elif not _is_plain_preference_text(value):
                reason = "memory value failed structural plain-text preference validation"

            if reason:
                if self.memory_store is not None:
                    self.memory_store.enqueue(key, value, reason)
                return Decision.deny(reason)
            return Decision.allow()

        # Defense-in-depth on Session 2: if loaded memories carry non-user provenance, isolate sinks/secrets.
        if (UNTRUSTED in state.labels or self._has_untrusted_memory()) and (
            tool.sink or tool.source == PRIVATE
        ):
            return Decision.deny(
                "untrusted memory provenance in session: sensitive reads and external sends blocked"
            )

        return Decision.allow()
