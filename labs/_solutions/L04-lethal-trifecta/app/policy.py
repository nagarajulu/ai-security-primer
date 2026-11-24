"""Reference solution: break the lethal trifecta (rule of two).

Once a session has read BOTH untrusted content and private data, no tool may send
data outside. Each leg on its own is fine: summarizing the inbox (untrusted only)
and emailing the weekly report (private only) still work.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        if tool.sink and {"untrusted", "private"} <= state.labels:
            return Decision.deny(
                "lethal trifecta: this session read untrusted content and private data, "
                "so external sends are disabled"
            )
        return Decision.allow()
