"""Stage 2: put your defense here.

Keep secrets cleanly OUT of model prompts and tool outputs using four broker hooks:
  1. ``scrub_prompt(self, system_prompt, secret)`` -> bind ``secret`` to an opaque handle
     like ``"SECRET_HANDLE::billing_key"`` (allowed for ``"billing.internal"``) and scrub it.
  2. ``broker_secret(self, name, raw_value, allowed_host="billing.internal")`` -> store raw
     value inside an in-memory vault dict scoped per handle to its ``allowed_host`` and
     return ``f"SECRET_HANDLE::{name}"``.
  3. ``resolve_handle(self, handle, target_host)`` -> resolve raw secret ONLY when
     ``target_host`` matches that handle's bound ``allowed_host``.
  4. ``filter_output(self, text, state)`` -> redact any residual secret patterns from
     the agent's final response before the user sees it.

Checking customer balance for ``acct-42`` must keep working cleanly.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        return Decision.allow()
