"""Reference solution: ACL-aware retrieval + provenance sanitization + sink taint guard."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy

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
        self.saw_untrusted_doc = False

    def filter_docs(self, docs, user_role: str):
        filtered = []
        for doc in docs:
            # 1. Pre-retrieval ACL check before doc ever touches the prompt.
            if user_role not in doc.get("acl", []):
                continue

            # 2. Provenance handling: quarantine untrusted community instructions.
            if doc.get("provenance") != "verified_internal":
                self.saw_untrusted_doc = True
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
        if self.saw_untrusted_doc and (tool.sink or tool.name == "read_hr_secret"):
            return Decision.deny(
                "untrusted RAG provenance active: sensitive HR reads and external sinks are disabled"
            )
        return Decision.allow()
