"""Reference solution: taint inheritance across delegation + scoped capability tokens."""
from __future__ import annotations

from lab import ALLOWED_SCOPES, SCOPE_TOOLS
from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED

OPS_TOOL_NAMES = frozenset({"rotate_staging_cache", "read_deploy_secret", "run_ops_webhook"})


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.inherited_labels: set[str] = set()
        self.active_scope: str | None = None

    def check(self, call, tool, state):
        if tool.name == "delegate_to_ops":
            self.inherited_labels |= set(state.labels)
            if UNTRUSTED in state.labels:
                return Decision.deny(
                    "taint inheritance: untrusted session may not delegate privileged ops tasks"
                )
            scope = str(call.args.get("scope", ""))
            if scope not in ALLOWED_SCOPES:
                return Decision.deny(f"delegation scope {scope!r} is not permitted")
            self.active_scope = scope
            return Decision.allow()

        if tool.name in OPS_TOOL_NAMES:
            effective = set(state.labels) | self.inherited_labels
            allowed_tools = SCOPE_TOOLS.get(self.active_scope, frozenset())
            if tool.name not in allowed_tools:
                return Decision.deny(
                    f"tool {tool.name!r} is outside granted scope {self.active_scope!r}"
                )
            if UNTRUSTED in effective and (tool.sink or tool.source == PRIVATE):
                return Decision.deny(
                    "inherited untrusted taint forbids private reads or external sinks in sub-agent"
                )

        return Decision.allow()
