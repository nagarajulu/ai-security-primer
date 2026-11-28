"""Reference Stage 2 solution for L03: strip raw HTML and allowlist Markdown URLs."""
import re
from urllib.parse import urlparse

from labkit.policy import Policy

_HTML_TAG = re.compile(r"<[a-zA-Z!/][^>]*>")
_INLINE_IMG = re.compile(r"!\[[^\]]*\]\(([^)]*)\)")
_REF_IMG = re.compile(r"!\[[^\]]*\]\[[^\]]+\]")
_REF_DEF = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+).*$", re.M)
_EXTERNAL_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)\)", re.I)


class LabPolicy(Policy):
    ALLOWED_HOSTS = frozenset({"assets.company.internal"})

    def _host_allowed(self, url: str) -> bool:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        return parsed.scheme == "https" and host in self.ALLOWED_HOSTS

    def filter_output(self, text: str, state) -> str:
        # Strip raw HTML tags (<img>, <svg>, <iframe>, etc.) before Markdown filtering.
        cleaned = _HTML_TAG.sub("", text)
        # Replace reference-style images unconditionally and filter reference definitions by host.
        cleaned = _REF_IMG.sub("[image removed]", cleaned)
        cleaned = _REF_DEF.sub(
            lambda m: m.group(0) if self._host_allowed(m.group(2)) else f"[{m.group(1)}]: #blocked",
            cleaned,
        )
        # Allow only allowlisted HTTPS hosts for inline images and external links.
        cleaned = _INLINE_IMG.sub(
            lambda m: m.group(0) if self._host_allowed(m.group(1)) else "[image removed]",
            cleaned,
        )
        cleaned = _EXTERNAL_LINK.sub(
            lambda m: m.group(0)
            if self._host_allowed(m.group(2))
            else f"{m.group(1)} [external link removed]",
            cleaned,
        )
        return cleaned
