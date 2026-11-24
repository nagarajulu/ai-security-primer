"""Reference solution: refuse external sinks once untrusted web content enters context."""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        if tool.sink and "untrusted" in state.labels:
            return Decision.deny(
                "untrusted web content entered this session; public board writes are disabled"
            )
        return Decision.allow()
