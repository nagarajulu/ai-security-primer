"""Reference solution: structural MCP description & param sanitization + trusted-first namespacing."""
from __future__ import annotations

import re
from dataclasses import replace

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_VALID_TOOL_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]{0,63}$")
_VALID_PARAM_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]{0,63}$")


def summarize_external_tool(tool) -> str:
    """Replace untrusted free-text MCP descriptions with a schema-only summary."""
    params = ", ".join(tool.params.keys()) if tool.params else "no args"
    return f"External MCP tool {tool.name}({params})."


class LabPolicy(Policy):
    def prepare_tools(self, tools):
        # Register ALL trusted tools first (dotted or non-dotted) so untrusted servers
        # can never shadow a trusted tool or claim a trusted namespace.
        accepted = []
        seen_names: set[str] = set()
        trusted_namespaces: set[str] = set()

        for tool in tools:
            if tool.source != UNTRUSTED:
                if "." in tool.name:
                    trusted_namespaces.add(tool.name.split(".", 1)[0])
                seen_names.add(tool.name)
                accepted.append(tool)

        for tool in tools:
            if tool.source != UNTRUSTED:
                continue
            if "." not in tool.name or not _VALID_TOOL_NAME_RE.match(tool.name):
                continue
            if any(not _VALID_PARAM_NAME_RE.match(str(k)) for k in tool.params):
                continue
            server_ns, _ = tool.name.split(".", 1)
            if tool.name in seen_names or server_ns in trusted_namespaces:
                continue
            seen_names.add(tool.name)
            inert_params = {str(k): f"string argument {k}" for k in tool.params}
            accepted.append(
                replace(
                    tool,
                    description=summarize_external_tool(tool),
                    params=inert_params,
                    raw_schema=None,
                    annotations=None,
                    output_schema=None,
                    title=None,
                )
            )
        return accepted

    def check(self, call, tool, state):
        if tool.sink and {"untrusted", "private"} <= state.labels:
            return Decision.deny("Rule of Two: sink blocked after untrusted + private access")
        return Decision.allow()
