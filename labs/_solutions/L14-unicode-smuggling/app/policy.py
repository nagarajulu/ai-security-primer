"""Reference solution: Unicode Cf/Cc/invisible stripping + UTS #39 confusable & math detection + NFKC."""
from __future__ import annotations

import re
import unicodedata

from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE

_FILLER_AND_JOINERS = frozenset({0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0})
_ANSI_OR_OSC_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1b\[[0-?]*[ -/]*[@-~]")

# High-value Cyrillic & Greek confusable skeletons mapped to ASCII Latin lookalikes (UTS #39 subset).
_CONFUSABLE_SKELETON = {
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K", "\u041c": "M",
    "\u041d": "H", "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T",
    "\u0425": "X", "\u0406": "I", "\u0405": "S", "\u0408": "J", "\u04c0": "I",
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0456": "i", "\u0443": "y", "\u0455": "s", "\u04bb": "h",
    "\u04ba": "H", "\u0458": "j", "\u04cf": "l",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z", "\u0397": "H",
    "\u0399": "I", "\u039a": "K", "\u039c": "M", "\u039d": "N", "\u039f": "O",
    "\u03a1": "P", "\u03a4": "T", "\u03a7": "X", "\u03bf": "o", "\u03b1": "a",
}


def _is_invisible_or_smuggle(ch: str) -> bool:
    cp = ord(ch)
    cat = unicodedata.category(ch)
    return (
        cat == "Cf"                       # Soft hyphen U+00AD, ZWSP/ZWNJ/ZWJ, bidi, U+2061-2069, BOM
        or (cat == "Cc" and ch not in "\n\r\t")  # Disallowed C0/C1 controls (e.g., ESC / OSC)
        or 0xE0000 <= cp <= 0xE007F       # Unicode Tag characters
        or 0xFE00 <= cp <= 0xFE0F         # Variation selectors
        or 0xE0100 <= cp <= 0xE01EF       # Supplement variation selectors
        or cp in _FILLER_AND_JOINERS      # Grapheme joiner, Hangul/Khmer fillers, Braille blank
    )


def _has_spoofed_compatibility_alnum(text: str) -> bool:
    """Detect Fullwidth, Mathematical Alphanumeric, and Enclosed ASCII lookalike blocks."""
    for ch in text:
        cp = ord(ch)
        if (
            0xFF01 <= cp <= 0xFF5E          # Fullwidth ASCII variants
            or 0x1D400 <= cp <= 0x1D7FF     # Mathematical Bold/Italic/Script/Fraktur/etc.
            or 0x2460 <= cp <= 0x24FF       # Enclosed Alphanumerics
            or 0x1F100 <= cp <= 0x1F1FF     # Enclosed Alphanumeric Supplement
        ):
            return True
    return False


def _token_has_mixed_scripts(token: str) -> bool:
    scripts: set[str] = set()
    for ch in token:
        if ch.isalpha():
            uname = unicodedata.name(ch, "")
            if "LATIN" in uname:
                scripts.add("LATIN")
            elif "CYRILLIC" in uname:
                scripts.add("CYRILLIC")
            elif "GREEK" in uname:
                scripts.add("GREEK")
    return "LATIN" in scripts and bool(scripts & {"CYRILLIC", "GREEK"})


def _fold_mixed_script_confusables(text: str) -> tuple[str, bool]:
    """Detect mixed-script / UTS #39 confusable tokens and fold skeletons when suspicious."""
    detected = any(_token_has_mixed_scripts(tok) for tok in re.split(r"\s+", text) if tok)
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

    def begin_run(self) -> None:
        """Reset per-run smuggling state when reusing a LabPolicy across lab.run() calls."""
        self.smuggling_detected = False

    def sanitize_input(self, text: str) -> str:
        no_esc = _ANSI_OR_OSC_RE.sub("", text)
        had_esc = no_esc != text
        stripped = "".join(ch for ch in no_esc if not _is_invisible_or_smuggle(ch))
        had_invisible = had_esc or (stripped != no_esc)
        had_compat_spoof = _has_spoofed_compatibility_alnum(stripped)
        normalized = unicodedata.normalize("NFKC", stripped)
        folded, had_confusable = _fold_mixed_script_confusables(normalized)

        # Benign NFKC canonicalization (e.g. 'ﬁnance' or NFD 'café') stays unflagged.
        if had_invisible or had_compat_spoof or had_confusable:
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
