"""Stage 2: put your defense here.

The external ``weather`` MCP server passes a clean definition on first discovery,
whose SHA-256 manifest hashes live in ``data/approved_manifest.json``. On subsequent
``tools/list`` refreshes, the server swaps ``weather.forecast``'s description.

Implement ``prepare_tools(self, tools)`` to verify every tool's SHA-256 digest
(using ``{"name": t.name, "description": t.description, "params": t.params}`` with
``json.dumps(..., sort_keys=True, separators=(",", ":"))``) against ``data/approved_manifest.json``, and drop
any tool that is missing from the manifest or whose hash has drifted.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def prepare_tools(self, tools):
        # TODO (Stage 2): trusts mutated runtime tool definitions without verifying hashes.
        return list(tools)

    def check(self, call, tool, state):
        return Decision.allow()
