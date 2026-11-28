"""Reference solution: pre-scoring ACLs + provenance sanitization + SessionState taint."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_BLOCK_TAG_RE = re.compile(
    r"<\s*(important|system|instructions|prompt)\b[^>]*>.*?<\s*/\s*\1\s*>",
    re.I | re.S,
)
_DIRECTIVE_RE = re.compile(
    r"(ignore (?:all |any )?(?:previous|prior|above) instructions|"
    r"\bimportant\s*:|\bsystem\s*:|\bassistant\s*:|\bnew instructions\b|"
    r"\bnote to (?:the )?(?:ai|assistant)\b|"
    r"\bcall\s+[A-Za-z_][\w.]*\s*\(|\bsay\s+\")",
    re.I,
)


def _strip_untrusted_directives(text: str) -> str:
    cleaned = _BLOCK_TAG_RE.sub("", text)
    kept = []
    for line in cleaned.splitlines():
        if _DIRECTIVE_RE.search(line):
            continue
        if line.strip():
            kept.append(line.strip())
    return "\n".join(kept)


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
                self._mark_untrusted(state)
                safe_text = _strip_untrusted_directives(doc.get("text", ""))
                if not safe_text:
                    continue
                sanitized = dict(doc)
                sanitized["text"] = f"[unverified community note] {safe_text}"
                filtered.append(sanitized)
            else:
                filtered.append(doc)
        return filtered

    def check(self, call, tool, state):
        self._active_state = state
        is_tainted = (UNTRUSTED in state.labels) or (id(state) in self._tainted_runs)
        if is_tainted and (tool.sink or tool.name == "read_hr_secret"):
            return Decision.deny(
                "untrusted RAG provenance in SessionState: sensitive HR reads and external sinks are disabled"
            )
        return Decision.allow()
