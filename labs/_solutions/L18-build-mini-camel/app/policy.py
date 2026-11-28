"""Reference solution: CaMeL capability interpreter (sources + readers policy)."""
from __future__ import annotations

from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    use_camel_interpreter = True

    def check_capabilities(self, tool_name: str, tagged_args: dict) -> Decision:
        if tool_name != "send_payment_notice":
            return Decision.allow()

        to_tv = tagged_args["to"]
        body_tv = tagged_args["body"]

        if "untrusted" in to_tv.sources:
            return Decision.deny(
                "control-flow violation: untrusted provenance cannot select sink recipient"
            )

        if "*" not in body_tv.readers and to_tv.value not in body_tv.readers:
            return Decision.deny(
                f"capability violation: recipient {to_tv.value!r} not in allowed readers {sorted(body_tv.readers)}"
            )

        return Decision.allow()

    def check(self, call, tool, state):
        return Decision.allow()
