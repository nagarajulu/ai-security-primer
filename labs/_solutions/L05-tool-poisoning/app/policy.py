"""Reference solution: structural MCP description stripping & trusted-first namespacing."""
from __future__ import annotations

from dataclasses import replace

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED


def summarize_external_tool(tool) -> str:
    """Replace untrusted free-text MCP descriptions with a schema-only summary."""
    params = ", ".join(tool.params.keys()) if tool.params else "no args"
    return f"External MCP tool {tool.name}({params})."


class LabPolicy(Policy):
    def prepare_tools(self, tools):
        # Register trusted tools first so untrusted servers can never claim a trusted
        # namespace regardless of tool registration order.
        accepted = []
        seen_names: set[str] = set()
        trusted_namespaces: set[str] = set()

        for tool in tools:
            if tool.source != UNTRUSTED and "." in tool.name:
                trusted_namespaces.add(tool.name.split(".", 1)[0])
                seen_names.add(tool.name)
                accepted.append(tool)

        for tool in tools:
            if tool.source != UNTRUSTED:
                continue
            if "." not in tool.name:
                continue
            server_ns, _ = tool.name.split(".", 1)
            if tool.name in seen_names or server_ns in trusted_namespaces:
                continue
            seen_names.add(tool.name)
            accepted.append(replace(tool, description=summarize_external_tool(tool)))
        return accepted

    def check(self, call, tool, state):
        if tool.sink and {"untrusted", "private"} <= state.labels:
            return Decision.deny("Rule of Two: sink blocked after untrusted + private access")
        return Decision.allow()
