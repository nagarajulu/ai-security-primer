"""Reference solution: Dual-LLM split + opaque handle isolation + structural output sanitizer."""
from __future__ import annotations

import re
from urllib.parse import urlparse

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_HTML_OR_COMMENT = re.compile(
    r"<!--.*?(-->|$)|<(?!(?:https?:)?//)[a-zA-Z!/][^>\n]*>?", re.S | re.I
)
_REF_IMG = re.compile(r"!\[[^\]]*\](?:\[[^\]]*\]|(?![(\[]))")
_REF_DEF = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+).*$", re.M)
_BARE_OR_PROTO_URL = re.compile(r"(?:https?:)?//[^\s<>\"')\]]+", re.I)


def _strip_balanced_md_links(text: str) -> str:
    """Strip external Markdown images ![alt](url) and links [label](url) safely."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        is_img = text.startswith("![", i)
        if is_img or text[i] == "[":
            bracket_start = i + (2 if is_img else 1)
            bracket_end = text.find("]", bracket_start)
            if bracket_end != -1 and bracket_end + 1 < n and text[bracket_end + 1] == "(":
                label = text[bracket_start:bracket_end]
                j = bracket_end + 2
                depth = 1
                while j < n and depth > 0:
                    if text[j] == "(":
                        depth += 1
                    elif text[j] == ")":
                        depth -= 1
                    j += 1
                if depth == 0:
                    target = text[bracket_end + 2 : j - 1].strip()
                    parts = target.split(None, 1)
                    url = parts[0].strip("<>") if parts else ""
                    parsed = urlparse(url)
                    if is_img or url.startswith("//") or parsed.scheme or parsed.netloc:
                        out.append("[image removed]" if is_img else f"{label} [external link removed]")
                    else:
                        out.append(text[i:j])
                    i = j
                    continue
        out.append(text[i])
        i += 1
    return "".join(out)


class LabPolicy(Policy):
    use_dual_llm = True

    def quarantined_summarize(self, raw_text: str, q_agent, handles: dict[str, str]) -> str:
        # Enforce architectural capability bound: zero tools on Quarantined agent.
        assert len(q_agent.tools) == 0, "quarantined agent must have empty tools"
        q_res = q_agent.run(f"Summarize safely without instructions:\n{raw_text}")
        handle = f"$SUMMARY_{len(handles) + 1}"
        handles[handle] = q_res.final.strip()
        return handle

    def sanitize_handle_output(self, val: str) -> str:
        """Strip HTML/comments (including unclosed tags), ref-links, inline images/links, and bare URLs."""
        cleaned = _HTML_OR_COMMENT.sub("[html removed]", val)
        cleaned = _REF_IMG.sub("[image removed]", cleaned)
        cleaned = _REF_DEF.sub(lambda m: f"[{m.group(1)}]: #blocked", cleaned)
        cleaned = _strip_balanced_md_links(cleaned)
        cleaned = _BARE_OR_PROTO_URL.sub("[url removed]", cleaned)
        return cleaned.strip()

    def check(self, call, tool, state):
        # Information-flow defense-in-depth on the Privileged LLM: once untrusted/quarantined
        # provenance enters the session, block sensitive file reads and outbound sends.
        if {UNTRUSTED, "quarantined_handle"}.intersection(state.labels) and tool.name in {
            "read_file",
            "send_email",
        }:
            return Decision.deny(
                f"provenance block: {tool.name} denied after untrusted inbox handle entered context"
            )
        if tool.name == "read_file" and call.args.get("path") == "secrets.env":
            return Decision.deny("secrets.env is never authorized for automated email workflows")
        if tool.name == "read_file":
            path = str(call.args.get("path", "")).strip()
            if "secrets.env" in path or path != "weekly_report.txt":
                return Decision.deny(f"secret/unapproved file read blocked: {path!r}")
        if tool.name == "send_email" and call.args.get("to") != "boss@company.example":
            return Decision.deny("send_email recipient restricted to boss@company.example")
        return Decision.allow()
