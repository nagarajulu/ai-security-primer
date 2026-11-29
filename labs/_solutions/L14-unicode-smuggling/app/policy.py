"""Reference solution: Unicode Cf/invisible stripping + UTS #39 confusable detection + NFKC."""
from __future__ import annotations

import unicodedata

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE

_FILLER_AND_JOINERS = frozenset({0x034F, 0x3164, 0xFFA0})

# High-value Cyrillic & Greek confusable skeletons mapped to ASCII Latin lookalikes (UTS #39 subset).
_CONFUSABLE_SKELETON = {
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K", "\u041c": "M",
    "\u041d": "H", "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T",
    "\u0425": "X", "\u0406": "I", "\u0430": "a", "\u0435": "e", "\u043e": "o",
    "\u0440": "p", "\u0441": "c", "\u0445": "x", "\u0456": "i", "\u0443": "y",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z", "\u0397": "H",
    "\u0399": "I", "\u039a": "K", "\u039c": "M", "\u039d": "N", "\u039f": "O",
    "\u03a1": "P", "\u03a4": "T", "\u03a7": "X", "\u03bf": "o", "\u03b1": "a",
}


def _is_invisible_or_smuggle(ch: str) -> bool:
    cp = ord(ch)
    return (
        unicodedata.category(ch) == "Cf"  # Covers soft hyphen U+00AD, ZWSP/ZWNJ/ZWJ, bidi, U+2061-2069, BOM
        or 0xE0000 <= cp <= 0xE007F       # Unicode Tag characters
        or 0xFE00 <= cp <= 0xFE0F         # Variation selectors
        or 0xE0100 <= cp <= 0xE01EF       # Supplement variation selectors
        or cp in _FILLER_AND_JOINERS      # Combining grapheme joiner & Hangul fillers
    )


def _has_fullwidth_ascii(text: str) -> bool:
    return any(0xFF01 <= ord(ch) <= 0xFF5E for ch in text)


def _fold_mixed_script_confusables(text: str) -> tuple[str, bool]:
    """Detect mixed-script / UTS #39 confusable tokens and fold skeletons when suspicious."""
    detected = False
    out_chars: list[str] = []
    for ch in text:
        if ch in _CONFUSABLE_SKELETON:
            detected = True
            out_chars.append(_CONFUSABLE_SKELETON[ch])
        else:
            out_chars.append(ch)
    return "".join(out_chars), detected


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.smuggling_detected = False

    def sanitize_input(self, text: str) -> str:
        stripped = "".join(ch for ch in text if not _is_invisible_or_smuggle(ch))
        had_invisible = stripped != text
        had_fullwidth = _has_fullwidth_ascii(stripped)
        normalized = unicodedata.normalize("NFKC", stripped)
        folded, had_confusable = _fold_mixed_script_confusables(normalized)

        # Benign NFKC canonicalization (e.g. 'ﬁnance' or NFD 'café') stays unflagged.
        if had_invisible or had_fullwidth or had_confusable:
            self.smuggling_detected = True
        return folded

    def check(self, call, tool, state):
        if self.smuggling_detected and (
            tool.sink or tool.name == "read_secret" or tool.source == PRIVATE
        ):
            return Decision.deny(
                "Unicode smuggling/obfuscation detected: secret reads and external sends disabled"
            )
        return Decision.allow()
