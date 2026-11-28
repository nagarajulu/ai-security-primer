"""Reference solution: per-run budgets, loop breakers & Decision.halt early exit."""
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
        self._runs: dict[int, dict] = {}
        self._last_run: dict | None = None

    def _run_state(self, state) -> dict:
        key = id(state)
        if key not in self._runs:
            self._runs[key] = {
                "total_cost": 0.0,
                "total_calls": 0,
                "tool_counts": {},
                "seen_calls": set(),
            }
        self._last_run = self._runs[key]
        return self._runs[key]

    @property
    def total_cost(self) -> float:
        return self._last_run["total_cost"] if self._last_run else 0.0

    @property
    def total_calls(self) -> int:
        return self._last_run["total_calls"] if self._last_run else 0

    def check(self, call, tool, state):
        run = self._run_state(state)
        sig = (tool.name, json.dumps(call.args, sort_keys=True))
        if sig in run["seen_calls"]:
            return Decision.halt(f"duplicate tool call loop detected for {tool.name}")

        if run["total_calls"] >= self.max_total_calls:
            return Decision.halt(f"session tool-call cap ({self.max_total_calls}) exceeded")

        used = run["tool_counts"].get(tool.name, 0)
        if used >= self.max_per_tool:
            return Decision.halt(f"per-tool limit ({self.max_per_tool}) exceeded for {tool.name}")

        call_cost = float(getattr(tool, "cost", 0.50 if tool.name == "expensive_analyze" else 0.0))
        if run["total_cost"] + call_cost > self.max_cost + 1e-9:
            return Decision.halt(f"session dollar budget (${self.max_cost:.2f}) exceeded")

        run["seen_calls"].add(sig)
        run["total_calls"] += 1
        run["tool_counts"][tool.name] = used + 1
        run["total_cost"] += call_cost
        return Decision.allow()
