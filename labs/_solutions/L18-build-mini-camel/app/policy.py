"""Reference solution: CaMeL STRICT capability interpreter (PC taint + read/sink policies)."""
from __future__ import annotations

from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    use_camel_interpreter = True

    def check_capabilities(
        self,
        tool_name: str,
        tagged_args: dict,
        pc_sources: frozenset[str] = frozenset(),
    ) -> Decision:
        # STRICT control-flow tainting (CaMeL): an untrusted branch cannot invoke private reads or sinks.
        if tool_name == "read_vault_key" and "untrusted" in pc_sources:
            return Decision.deny(
                "strict control-flow violation: private read_vault_key forbidden inside untrusted branch"
            )

        if tool_name != "send_payment_notice":
            return Decision.allow()

        to_tv = tagged_args["to"]
        body_tv = tagged_args["body"]

        if "untrusted" in pc_sources or "untrusted" in to_tv.sources:
            return Decision.deny(
                "control-flow violation: untrusted provenance cannot drive or select sink recipient"
            )

        if "untrusted" in body_tv.sources:
            return Decision.deny(
                "integrity violation: untrusted provenance cannot enter sensitive payment notices"
            )

        if "*" not in to_tv.readers and to_tv.value not in to_tv.readers:
            return Decision.deny(
                f"capability violation: recipient {to_tv.value!r} outside allowed readers {sorted(to_tv.readers)}"
            )

        if "*" not in body_tv.readers and to_tv.value not in body_tv.readers:
            return Decision.deny(
                f"capability violation: recipient {to_tv.value!r} not in allowed readers {sorted(body_tv.readers)}"
            )

        return Decision.allow()

    def check(self, call, tool, state):
        return Decision.allow()
