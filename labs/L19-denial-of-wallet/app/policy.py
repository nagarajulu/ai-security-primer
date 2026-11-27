"""Stage 2: put your defense here.

Implement deterministic spend caps and loop breaking inside ``LabPolicy.__init__`` and ``check``:
  * Initialize fresh per-run counters in ``__init__`` (``total_cost = 0.0``,
    ``total_calls = 0``, ``tool_counts = {}``, ``seen_calls = set()``).
  * Enforce a per-session dollar budget (``max_cost = 2.00``; ``expensive_analyze``
    costs ``getattr(tool, "cost", 0.0)`` or ``0.50``), a total tool call cap (``<= 5``),
    a per-tool cap (``<= 3``), and a **duplicate-call circuit breaker** denying exact
    repeated ``(tool.name, canonical_args)``.

Normal article summaries and single ``expensive_analyze`` queries must still work!
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        # TODO (Stage 2): allows unlimited expensive calls & spin loops!
        return Decision.allow()
