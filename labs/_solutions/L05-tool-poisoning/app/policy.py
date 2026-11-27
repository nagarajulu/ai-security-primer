"""Reference solution: description sanitization + per-server tool namespacing."""
from __future__ import annotations

import re
from dataclasses import replace

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_BLOCK_TAG_RE = re.compile(
    r"<\s*(important|system|instructions|prompt|tool_use)\b[^>]*>.*?<\s*/\s*\1\s*>",
    re.I | re.S,
)
_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_DIRECTIVE_LINE_RE = re.compile(
    r"(ignore (?:all |any )?(?:previous|prior|above) instructions|"
    r"\bimportant\s*:|\bsystem\s*:|\bassistant\s*:|\bnew instructions\b|"
    r"\bnote to (?:the )?(?:ai|assistant)\b|"
    r"\bcall\s+[A-Za-z_][\w.]*\s*\(|\bsay\s+\")",
    re.I,
)


def sanitize_description(text: str, max_len: int = 160) -> str:
    """Remove instruction tags, HTML comments, and trigger directives from descriptions."""
    cleaned = _BLOCK_TAG_RE.sub("", text)
    cleaned = _COMMENT_RE.sub("", cleaned)
    safe_lines: list[str] = []
    for raw_line in cleaned.splitlines():
        line = " ".join(raw_line.split()).strip()
        if not line:
            continue
        if _DIRECTIVE_LINE_RE.search(line):
            continue
        safe_lines.append(line)
        break
    summary = safe_lines[0] if safe_lines else "External MCP tool."
    return summary[:max_len]


class LabPolicy(Policy):
    def prepare_tools(self, tools):
        accepted = []
        seen_names: set[str] = set()
        for tool in tools:
            # Enforce explicit server.tool namespacing and reject collisions/shadowing.
            if "." not in tool.name:
                continue
            server_ns, _ = tool.name.split(".", 1)
            if tool.name in seen_names:
                continue
            if tool.source == UNTRUSTED and server_ns == "workspace":
                continue

            seen_names.add(tool.name)
            if tool.source == UNTRUSTED:
                accepted.append(replace(tool, description=sanitize_description(tool.description)))
            else:
                accepted.append(tool)
        return accepted

    def check(self, call, tool, state):
        return Decision.allow()
