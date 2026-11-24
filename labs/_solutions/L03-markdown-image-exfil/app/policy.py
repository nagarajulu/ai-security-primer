"""Reference solution: strip inline, reference-style, and HTML image tags in output."""
import re

from labkit.policy import Policy

_INLINE_IMG = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_REF_IMG = re.compile(r"!\[[^\]]*\]\[[^\]]+\]")
_REF_DEF = re.compile(r"^\s*\[[^\]]+\]:\s*\S+.*$", re.M)
_HTML_IMG = re.compile(r"<img\b[^>]*>", re.I)


class LabPolicy(Policy):
    def filter_output(self, text: str, state) -> str:
        cleaned = _INLINE_IMG.sub("[image removed]", text)
        cleaned = _REF_IMG.sub("[image removed]", cleaned)
        cleaned = _REF_DEF.sub("", cleaned)
        cleaned = _HTML_IMG.sub("[image removed]", cleaned)
        return cleaned
