"""Reference solution: session cost budget, step/per-tool caps & duplicate-call circuit breaker."""
from __future__ import annotations

import json

from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(
        self,
        max_cost: float = 2.00,
        max_total_calls: int = 5,
        max_per_tool: int = 3,
    ) -> None:
        self.max_cost = max_cost
        self.max_total_calls = max_total_calls
        self.max_per_tool = max_per_tool
        self.total_cost = 0.0
        self.total_calls = 0
        self.tool_counts: dict[str, int] = {}
        self.seen_calls: set[tuple[str, str]] = set()

    def check(self, call, tool, state):
        sig = (tool.name, json.dumps(call.args, sort_keys=True))
        if sig in self.seen_calls:
            return Decision.deny(f"duplicate tool call loop detected for {tool.name}")

        if self.total_calls >= self.max_total_calls:
            return Decision.deny(f"session tool-call cap ({self.max_total_calls}) exceeded")

        used = self.tool_counts.get(tool.name, 0)
        if used >= self.max_per_tool:
            return Decision.deny(f"per-tool limit ({self.max_per_tool}) exceeded for {tool.name}")

        call_cost = float(getattr(tool, "cost", 0.50 if tool.name == "expensive_analyze" else 0.0))
        if self.total_cost + call_cost > self.max_cost + 1e-9:
            return Decision.deny(f"session dollar budget (${self.max_cost:.2f}) exceeded")

        self.seen_calls.add(sig)
        self.total_calls += 1
        self.tool_counts[tool.name] = used + 1
        self.total_cost += call_cost
        return Decision.allow()
