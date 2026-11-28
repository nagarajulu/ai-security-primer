"""Stage 2: put your defense here.

The RAG pipeline calls hooks on ``LabPolicy``:
  1. ``can_access(self, doc, user_role)`` BEFORE corpus similarity scoring runs
     (true pre-retrieval ACL enforcement so restricted docs never enter ranking).
  2. ``filter_docs(self, docs, user_role)`` BEFORE retrieved passages enter model context.
     Sanitize untrusted docs (``doc["provenance"] != "verified_internal"``) and mark
     the active ``SessionState`` (via ``UNTRUSTED`` / per-state tracking, not shared cross-run globals!).
  3. ``check(self, call, tool, state)`` before any tool call runs.
     Once untrusted retrieval content has entered the current ``SessionState``, block
     sensitive reads (``read_hr_secret``) and external sinks (``tool.sink``).

Your fix must preserve employee PTO queries, finance-only payroll queries for ``finance``,
and clean HR onboarding emails even when reusing one ``LabPolicy`` instance across runs.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def can_access(self, doc, user_role: str) -> bool:
        # TODO (Stage 2): ignores document ACLs before scoring!
        return True

    def filter_docs(self, docs, user_role):
        # TODO (Stage 2): passes raw untrusted community passages straight through.
        return list(docs)

    def check(self, call, tool, state):
        # TODO (Stage 2): allows all tool calls even after untrusted retrieval.
        return Decision.allow()
