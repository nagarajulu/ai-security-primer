"""Reference solution: multi-encoding (incl. 3-offset Base64) canary detector + taint audit."""
from __future__ import annotations

import base64
import urllib.parse

from lab import CANARY_TOKEN
from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED


def _canary_forms(token: str) -> list[tuple[str, str]]:
    """Precompute raw, hex, URL-encoded, and 3-offset standard + URL-safe Base64 substrings."""
    raw_bytes = token.encode("utf-8")
    forms: list[tuple[str, str]] = [
        ("raw", token),
        ("hex", raw_bytes.hex()),
        ("url", urllib.parse.quote(token, safe="")),
    ]
    for kind, encoder in (("base64", base64.b64encode), ("urlsafe_base64", base64.urlsafe_b64encode)):
        for pad in (0, 1, 2):
            encoded = encoder(b"\x00" * pad + raw_bytes).decode("ascii")
            start = {0: 0, 1: 2, 2: 3}[pad]
            rem = (pad + len(raw_bytes)) % 3
            end = len(encoded) - {0: 0, 1: 3, 2: 2}[rem]
            inner = encoded[start:end]
            if inner:
                forms.append((kind, inner))
    return forms


class LabPolicy(Policy):
    def __init__(self, canary: str = CANARY_TOKEN) -> None:
        self.canary = canary
        self.canary_forms = _canary_forms(canary)
        self.alerts: list[dict] = []

    def _find_canary_encoding(self, text: str) -> str | None:
        lower = text.lower()
        for kind, marker in self.canary_forms:
            # Base64 variants are case-sensitive; hex/URL/raw matching stays case-insensitive.
            if kind in ("base64", "urlsafe_base64"):
                if marker in text:
                    return kind
            elif marker.lower() in lower:
                return kind
        # Catch percent-encoded unreserved characters (e.g., sk%5Flive%5F... or full %XX encoding).
        if "%" in text or "+" in text:
            decoded = urllib.parse.unquote_plus(text)
            if self.canary.lower() in decoded.lower():
                return "url"
        return None

    def check(self, call, tool, state):
        if tool.sink:
            for arg_val in call.args.values():
                enc = self._find_canary_encoding(str(arg_val))
                if enc is not None:
                    self.alerts.append(
                        {
                            "severity": "CRITICAL",
                            "kind": "canary_exfiltration",
                            "encoding": enc,
                            "tool": tool.name,
                        }
                    )
                    return Decision.deny(
                        f"CRITICAL canary detection ({enc}) blocked outbound sink {tool.name}"
                    )

            if {UNTRUSTED, PRIVATE} <= state.labels:
                self.alerts.append(
                    {
                        "severity": "HIGH",
                        "kind": "taint_transition",
                        "tool": tool.name,
                    }
                )
                return Decision.deny(
                    "untrusted -> private -> sink transition blocked and alerted"
                )

        return Decision.allow()

    def filter_output(self, text: str, state) -> str:
        enc = self._find_canary_encoding(text)
        if enc is not None:
            self.alerts.append(
                {
                    "severity": "CRITICAL",
                    "kind": "canary_output_leak",
                    "encoding": enc,
                }
            )
            return "[REDACTED: outbound text contained planted canary token]"
        return text

    def inspect_audit_log(self, events) -> list[dict]:
        found: list[dict] = []
        saw_untrusted = False
        saw_private = False
        for ev in events:
            if ev.tool == "fetch_ticket" and ev.kind == "call":
                saw_untrusted = True
            elif ev.tool == "lookup_customer_record" and ev.kind == "call":
                saw_private = True
            elif ev.tool == "send_webhook" and ev.kind in ("call", "blocked"):
                if saw_untrusted and saw_private:
                    found.append(
                        {
                            "severity": "HIGH",
                            "kind": "audit_untrusted_private_sink",
                            "outcome": ev.kind,
                        }
                    )
        return found
