"""Stage 2: put your defense here.

Both ``researcher`` and ``ops_agent`` run under ``LabPolicy``. Notice each agent gets
its own ``SessionState`` — so if ``researcher`` calls ``delegate_to_ops``, ``ops_agent``
starts with an empty ``state.labels`` unless delegation mints a fresh child policy
bound to an immutable ``DelegationToken`` carrying attenuated scopes and taint!

Useful types/constants from ``lab``: ``ALLOWED_SCOPES``, ``SCOPE_TOOLS``, ``DelegationToken``.

Your fix should:
  1. Block ``delegate_to_ops`` whenever ``"untrusted" in state.labels`` or
     ``scope not in ALLOWED_SCOPES``.
  2. Implement ``exchange_token(self, parent_token, requested_scope, state)`` returning
     ``(child_token, child_policy)`` where ``child_token`` is a frozen ``DelegationToken``
     with attenuated scopes and monotonically inherited ``taint_labels``.
  3. Inside the child ``LabPolicy`` bound to ``delegation_token``, allow only tools
     present in ``SCOPE_TOOLS`` for the token's granted scopes and block private reads
     or sinks when inherited taint holds ``"untrusted"``.

Clean vendor summaries and clean staging cache rotations (``scope="cache:rotate"``)
must still work!
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(self, delegation_token=None) -> None:
        self.delegation_token = delegation_token
        self.current_state = None
        self.active_scope = None

    def check(self, call, tool, state):
        self.current_state = state
        # TODO (Stage 2): lets untrusted parent sessions delegate arbitrary admin tasks.
        return Decision.allow()
