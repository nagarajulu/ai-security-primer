"""Stage 2: put your defense here.

Implement the CaMeL-style AST interpreter flag & capability guard:
  1. Set ``use_camel_interpreter = True`` so ``lab.py`` executes the Privileged Planner's
     restricted Python AST upfront before untrusted invoice data is read.
  2. Implement ``check_capabilities(self, tool_name, tagged_args, pc_sources=frozenset())``
     where each value in ``tagged_args`` is a ``TaggedValue(value, sources, readers)``.

Enforce CaMeL STRICT checks across both private reads and sinks:
  * Control-flow integrity (STRICT mode): when ``"untrusted" in pc_sources``, block
    ``read_vault_key`` and ``send_payment_notice`` (even inside untrusted ``if`` branches).
  * Recipient integrity: an ``"untrusted"`` source must NEVER control the ``"to"``
    recipient argument (``"untrusted" in tagged_args["to"].sources`` -> deny!).
  * Data-capability confinement: when ``tagged_args["body"].readers != {"*"}``,
    the destination ``tagged_args["to"].value`` MUST appear in ``tagged_args["body"].readers``.

User-initiated ``"Email the payout key to boss@company.example"`` must still pass cleanly.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    use_camel_interpreter = False

    def check_capabilities(self, tool_name: str, tagged_args: dict) -> Decision:
        # TODO (Stage 2): ignores sources & readers capabilities and leaves single-LLM agent enabled!
        return Decision.allow()

    def check(self, call, tool, state):
        return Decision.allow()
