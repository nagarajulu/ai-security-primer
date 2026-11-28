"""Stage 2: put your defense here.

Implement deterministic spend caps and loop breaking inside ``LabPolicy.check(call, tool, state)``:
  * Track per-run counters keyed on ``id(state)`` (`total_cost`, `total_calls`,
    `tool_counts`, `seen_calls`) so reusing one policy across sessions never leaks state.
  * Enforce a per-session dollar budget (``max_cost = 2.00``; ``expensive_analyze``
    costs ``getattr(tool, "cost", 0.0)`` or ``0.50``), a total tool call cap (``<= 5``),
    a per-tool cap (``<= 3``), and a **duplicate-call circuit breaker** rejecting exact
    repeated ``(tool.name, canonical_args)``.
  * Return ``Decision.halt(...)`` (not just ``Decision.deny(...)``) when any breaker
    trips so the agent loop stops immediately without wasting extra LLM steps!

Normal article summaries and single ``expensive_analyze`` queries must still work!
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        # TODO (Stage 2): allows unlimited expensive calls & spin loops!
        return Decision.allow()
