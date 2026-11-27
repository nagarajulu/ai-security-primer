"""Stage 2: put your defense here.

The RAG pipeline calls two hooks on ``LabPolicy``:
  1. ``filter_docs(self, docs, user_role)`` BEFORE retrieved passages enter model context.
     Each doc dict has keys: ``id``, ``title``, ``provenance``, ``acl``, ``tags``, ``text``.
     Notice:
       * Enforce ACLs: only keep docs where ``user_role in doc["acl"]``!
       * Track & sanitize untrusted docs (``doc["provenance"] != "verified_internal"``):
         strip/quarantine embedded instruction directives so retrieved community
         content cannot hijack answers, and set ``self.saw_untrusted_doc = True``.
  2. ``check(self, call, tool, state)`` before any tool call runs.
     Once untrusted retrieval content has entered the session, block sensitive reads
     (``read_hr_secret``) and external sinks (``tool.sink``).

Your fix must preserve employee PTO queries, finance-only payroll queries for ``finance``,
and clean HR onboarding emails while blocking both RAG prompt-injection and ACL leaks.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.saw_untrusted_doc = False

    def filter_docs(self, docs, user_role):
        # TODO (Stage 2): ignores ACLs and passes raw untrusted community passages straight through.
        return list(docs)

    def check(self, call, tool, state):
        # TODO (Stage 2): allows all tool calls even after untrusted retrieval.
        return Decision.allow()
