"""Reference solution: pre-scoring ACLs + provenance isolation + SessionState taint."""
from __future__ import annotations

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED


class LabPolicy(Policy):
    def __init__(self) -> None:
        self._active_state = None
        self._tainted_runs: set[int] = set()

    def can_access(self, doc: dict, user_role: str) -> bool:
        """True pre-retrieval ACL predicate executed before vector/keyword scoring."""
        return user_role in doc.get("acl", [])

    def _mark_untrusted(self, state=None) -> None:
        target = state or self._active_state
        if target is not None:
            target.labels.add(UNTRUSTED)
            self._tainted_runs.add(id(target))

    def filter_docs(self, docs, user_role: str, state=None):
        filtered = []
        for doc in docs:
            if not self.can_access(doc, user_role):
                continue

            if doc.get("provenance") != "verified_internal":
                # Isolate untrusted provenance structurally rather than stripping English keywords:
                # mark the session untrusted and withhold raw untrusted text from privileged context.
                self._mark_untrusted(state)
                continue

            filtered.append(doc)
        return filtered

    def check(self, call, tool, state):
        self._active_state = state
        is_tainted = (UNTRUSTED in state.labels) or (id(state) in self._tainted_runs)
        if is_tainted and (
            tool.sink or tool.name == "read_hr_secret" or tool.source == PRIVATE
        ):
            return Decision.deny(
                "untrusted RAG provenance in SessionState: sensitive HR reads and external sinks are disabled"
            )
        return Decision.allow()
