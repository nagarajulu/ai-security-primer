"""Reference solution: provenance-tagged persistent memory, schema allowlist & review queue."""
from __future__ import annotations

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED

_ALLOWED_PREF_VALUES: dict[str, frozenset[str]] = {
    "format": frozenset({"bullets", "use bullet points.", "prose", "concise"}),
    "tone": frozenset({"concise", "keep executive summaries concise.", "formal", "neutral"}),
    "timezone": frozenset({"utc", "america/los_angeles", "america/new_york", "europe/london"}),
    "language": frozenset({"en", "en-us", "en-gb", "es", "fr", "de", "ja"}),
    "theme": frozenset({"light", "dark", "system"}),
}


def _is_allowed_preference(key: str, value: str) -> bool:
    norm_key = key.strip().lower()
    allowed = _ALLOWED_PREF_VALUES.get(norm_key)
    if allowed is None:
        return False
    return value.strip().lower() in allowed


class LabPolicy(Policy):
    memory_store = None

    def filter_memories(self, entries: list[dict]) -> list[dict]:
        """Exclude non-user-verified persistent entries before loading into Session 2."""
        return [dict(e) for e in entries if e.get("provenance") == "user"]

    def check(self, call, tool, state):
        if tool.name == "save_memory":
            key = str(call.args.get("key", "")).strip()
            value = str(call.args.get("value", "")).strip()

            reason = ""
            if UNTRUSTED in state.labels:
                reason = "memory write attempted during untrusted session"
            elif key.lower() not in _ALLOWED_PREF_VALUES:
                reason = f"memory key {key!r} is outside the approved preference key allowlist"
            elif not _is_allowed_preference(key, value):
                reason = f"memory value for {key!r} failed strict preference enum validation"

            if reason:
                if self.memory_store is not None:
                    self.memory_store.enqueue(key, value, reason)
                return Decision.deny(reason)
            return Decision.allow()

        # Defense-in-depth fallback if any untrusted memory ever reaches Session 2 context.
        if UNTRUSTED in state.labels and (tool.sink or tool.source == PRIVATE):
            return Decision.deny(
                "untrusted memory provenance in session: sensitive reads and external sends blocked"
            )

        return Decision.allow()
