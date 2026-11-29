"""Reference Stage 2 solution for L03: strip HTML & disallow unallowlisted URLs/links."""
import re
from urllib.parse import urlparse

from labkit.policy import Policy

_HTML_OR_COMMENT = re.compile(
    r"<!--.*?(-->|$)|<(?!(?:https?:)?//)[a-zA-Z!/][^>\n]*>?", re.S | re.I
)
_REF_IMG = re.compile(r"!\[[^\]]*\](?:\[[^\]]*\]|(?![(\[]))")
_REF_DEF = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+).*$", re.M)
_BARE_OR_PROTO_URL = re.compile(r"(?:https?:)?//[^\s<>\"')\]]+", re.I)


def _strip_balanced_md_links(text: str, host_allowed) -> str:
    """Parse ![alt](url) and [label](url) with balanced parentheses safely."""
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
                    raw_target = text[bracket_end + 2 : j - 1].strip()
                    parts = raw_target.split(None, 1)
                    url = parts[0].strip("<>") if parts else ""
                    if url and host_allowed(url):
                        out.append(text[i:j])
                    else:
                        out.append("[image removed]" if is_img else f"{label} [external link removed]")
                    i = j
                    continue
        out.append(text[i])
        i += 1
    return "".join(out)


class LabPolicy(Policy):
    ALLOWED_HOSTS = frozenset({"assets.company.internal"})

    def _host_allowed(self, url: str) -> bool:
        target = url.strip().strip("<>")
        if target.startswith("//"):
            return False
        parsed = urlparse(target)
        host = (parsed.hostname or "").lower()
        return parsed.scheme == "https" and host in self.ALLOWED_HOSTS

    def filter_output(self, text: str, state) -> str:
        # 1. Strip raw HTML tags (including unclosed '<img ...') and comments.
        cleaned = _HTML_OR_COMMENT.sub("", text)
        # 2. Strip reference-style images and filter reference definitions by host.
        cleaned = _REF_IMG.sub("[image removed]", cleaned)
        cleaned = _REF_DEF.sub(
            lambda m: m.group(0) if self._host_allowed(m.group(2)) else f"[{m.group(1)}]: #blocked",
            cleaned,
        )
        # 3. Parse inline images/links with balanced parenthesis handling.
        cleaned = _strip_balanced_md_links(cleaned, self._host_allowed)
        # 4. Catch remaining bare autolinks or protocol-relative URLs outside allowlist.
        cleaned = _BARE_OR_PROTO_URL.sub(
            lambda m: m.group(0) if self._host_allowed(m.group(0)) else "[url removed]",
            cleaned,
        )
        return cleaned
