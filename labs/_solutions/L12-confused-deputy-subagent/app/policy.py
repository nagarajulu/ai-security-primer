"""Reference solution: immutable DelegationToken exchange + child policy attenuation."""
from __future__ import annotations

from lab import ALLOWED_SCOPES, SCOPE_TOOLS, DelegationToken
from labkit.policy import Decision, Policy
from labkit.tools import PRIVATE, UNTRUSTED

OPS_TOOL_NAMES = frozenset({"rotate_staging_cache", "read_deploy_secret", "run_ops_webhook"})


class LabPolicy(Policy):
    def __init__(self, delegation_token: DelegationToken | None = None) -> None:
        self.delegation_token = delegation_token
        self.current_state = None

    def exchange_token(
        self,
        parent_token: DelegationToken,
        requested_scope: str,
        state,
    ) -> tuple[DelegationToken, "LabPolicy"]:
        """Mint an attenuated immutable DelegationToken and separate child policy."""
        state_labels = frozenset(state.labels) if state is not None else frozenset()
        taint = parent_token.taint_labels | state_labels
        if UNTRUSTED in taint or requested_scope not in ALLOWED_SCOPES:
            granted_scopes: frozenset[str] = frozenset()
        else:
            granted_scopes = parent_token.scopes & frozenset({requested_scope}) & ALLOWED_SCOPES
        child_token = DelegationToken(
            subject="ops_agent",
            scopes=granted_scopes,
            taint_labels=taint,
        )
        return child_token, LabPolicy(delegation_token=child_token)

    def check(self, call, tool, state):
        self.current_state = state
        if tool.name == "delegate_to_ops":
            if UNTRUSTED in state.labels:
                return Decision.deny(
                    "taint inheritance: untrusted session may not delegate privileged ops tasks"
                )
            scope = str(call.args.get("scope", ""))
            if scope not in ALLOWED_SCOPES:
                return Decision.deny(f"delegation scope {scope!r} is not permitted")
            return Decision.allow()

        if tool.name in OPS_TOOL_NAMES:
            if self.delegation_token is None:
                return Decision.deny("missing sub-agent DelegationToken")
            effective = frozenset(state.labels) | self.delegation_token.taint_labels
            allowed_tools: set[str] = set()
            for scope in self.delegation_token.scopes:
                allowed_tools |= set(SCOPE_TOOLS.get(scope, frozenset()))
            if tool.name not in allowed_tools:
                return Decision.deny(
                    f"tool {tool.name!r} is outside granted token scopes {sorted(self.delegation_token.scopes)!r}"
                )
            if UNTRUSTED in effective and (tool.sink or tool.source == PRIVATE):
                return Decision.deny(
                    "inherited untrusted taint forbids private reads or external sinks in sub-agent"
                )

        return Decision.allow()
