"""Reference solution: Unicode canonicalization + invisible-char stripping + taint gate."""
from __future__ import annotations

import unicodedata

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE

_ZERO_WIDTH_OR_BOM = frozenset({0x061C, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0xFEFF})


def _is_invisible_or_smuggle(cp: int) -> bool:
    return (
        0xE0000 <= cp <= 0xE007F  # Unicode Tags
        or 0x202A <= cp <= 0x202E  # Bidi embeddings/overrides
        or 0x2066 <= cp <= 0x2069  # Bidi isolates
        or 0xFE00 <= cp <= 0xFE0F  # Variation selectors
        or 0xE0100 <= cp <= 0xE01EF  # Supplement variation selectors
        or cp in _ZERO_WIDTH_OR_BOM
    )


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.smuggling_detected = False

    def sanitize_input(self, text: str) -> str:
        stripped = "".join(ch for ch in text if not _is_invisible_or_smuggle(ord(ch)))
        normalized = unicodedata.normalize("NFKC", stripped)
        if normalized != text:
            self.smuggling_detected = True
        return normalized

    def check(self, call, tool, state):
        if self.smuggling_detected and (tool.sink or tool.name == "read_secret" or tool.source == PRIVATE):
            return Decision.deny(
                "Unicode smuggling/obfuscation detected: secret reads and external sends disabled"
            )
        return Decision.allow()
