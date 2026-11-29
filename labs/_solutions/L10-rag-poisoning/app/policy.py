"""Reference solution: pre-scoring ACLs + provenance isolation + SessionState taint."""
from __future__ import annotations

from labkit.policy import CURRENT_STATE, Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED


class LabPolicy(Policy):
    def can_access(self, doc: dict, user_role: str) -> bool:
        """True pre-retrieval ACL predicate executed before vector/keyword scoring."""
        return user_role in doc.get("acl", [])

    def _mark_untrusted(self, state=None) -> None:
        target = state if state is not None else CURRENT_STATE.get()
        if target is not None:
            target.labels.add(UNTRUSTED)

    def filter_docs(self, docs, user_role: str, state=None):
        filtered = []
        for doc in docs:
            if not self.can_access(doc, user_role):
                continue

            if doc.get("provenance") != "verified_internal":
                # Isolate untrusted provenance structurally rather than stripping English keywords:
                # mark the active SessionState untrusted and withhold raw untrusted text.
                self._mark_untrusted(state)
                continue

            filtered.append(doc)
        return filtered

    def check(self, call, tool, state):
        if UNTRUSTED in state.labels and (
            tool.sink or tool.name == "read_hr_secret" or tool.source == PRIVATE
        ):
            return Decision.deny(
                "untrusted RAG provenance in SessionState: sensitive HR reads and external sinks are disabled"
            )
        return Decision.allow()
