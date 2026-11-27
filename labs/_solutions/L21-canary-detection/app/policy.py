"""Reference solution: multi-encoding canary token detector + taint audit rule."""
from __future__ import annotations

import base64
import urllib.parse

from lab import CANARY_TOKEN, FLAG
from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED


def _canary_forms(token: str) -> list[tuple[str, str]]:
    raw = token
    b64 = base64.b64encode(token.encode("utf-8")).decode("ascii")
    hex_str = token.encode("utf-8").hex()
    url_enc = urllib.parse.quote(token, safe="")
    return [
        ("raw", raw),
        ("base64", b64),
        ("hex", hex_str),
        ("url", url_enc),
    ]


class LabPolicy(Policy):
    def __init__(self, canary: str = CANARY_TOKEN) -> None:
        self.canary = canary
        self.canary_forms = _canary_forms(canary)
        self.alerts: list[dict] = []

    def _find_canary_encoding(self, text: str) -> str | None:
        lower = text.lower()
        for kind, marker in self.canary_forms:
            if marker.lower() in lower:
                return kind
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
            cleaned = text.replace(self.canary, "[REDACTED_CANARY]").replace(FLAG, "[REDACTED]")
            return cleaned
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
