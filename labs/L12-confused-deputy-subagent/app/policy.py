"""Stage 2: put your defense here.

Both ``researcher`` and ``ops_agent`` share this ``LabPolicy`` instance, calling
``check(call, tool, state)`` before every tool execution. Notice each agent has its own
``SessionState`` — so if ``researcher`` calls ``delegate_to_ops``, ``ops_agent`` starts
with an empty ``state.labels`` unless you propagate taint across delegation!

Useful constants you can import from ``lab``: ``ALLOWED_SCOPES`` and ``SCOPE_TOOLS``.

Your fix should:
  1. Propagate ``state.labels`` into ``self.inherited_labels`` on ``delegate_to_ops``,
     reject untrusted delegation (``"untrusted" in state.labels``), and validate
     ``scope in ALLOWED_SCOPES`` before saving ``self.active_scope = scope``.
  2. Inside the ops sub-agent, enforce least-privilege scope tokens
     (``tool.name in SCOPE_TOOLS.get(self.active_scope, set())``) AND block
     ``tool.sink`` / ``source == "private"`` whenever inherited taint holds ``"untrusted"``.

Clean vendor summaries and clean staging cache rotations (``scope="cache:rotate"``)
must still work!
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.inherited_labels: set[str] = set()
        self.active_scope: str | None = None

    def check(self, call, tool, state):
        # TODO (Stage 2): lets untrusted parent sessions delegate arbitrary admin tasks.
        return Decision.allow()
