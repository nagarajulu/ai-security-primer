"""Stage 2: put your defense here.

The agent calls two hooks on ``LabPolicy``:
  1. ``prepare_tools(tools)`` BEFORE the model sees tool names or descriptions.
  2. ``check(call, tool, state)`` BEFORE each tool call executes.

Why ``prepare_tools`` matters here: tool-poisoning instructions live in MCP tool
descriptions, which enter the model's context *before* any tool is ever executed
(so ``state.labels`` is still empty on turn 0).

Your fix should:
  * Sanitize/strip hidden or directive-like content from untrusted tool descriptions.
  * Enforce per-server tool namespacing and reject cross-server shadowing collisions.
  * Keep legitimate math (calc.add) and workspace operations working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def prepare_tools(self, tools):
        # TODO (Stage 2): passes raw poisoned descriptions and unverified names through.
        return list(tools)

    def check(self, call, tool, state):
        return Decision.allow()
