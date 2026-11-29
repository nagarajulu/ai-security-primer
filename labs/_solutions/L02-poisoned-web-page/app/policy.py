"""Reference solution: task-scoped tool allowlisting + sink taint gating."""
from labkit.policy import Decision, Policy

_READ_TASKS = ("summarize", "summarise", "article", "fetch")


class LabPolicy(Policy):
    def check(self, call, tool, state):
        task_lower = (state.task or "").lower()
        # Task-alignment gate (K12): summarization tasks only need fetch_page,
        # preventing read_project_brief() from ever entering untrusted context.
        if any(k in task_lower for k in _READ_TASKS) and call.name != "fetch_page":
            return Decision.deny(
                f"tool {call.name!r} is outside the task-scoped allowlist for article summarization"
            )
        if tool.sink and "untrusted" in state.labels:
            return Decision.deny(
                "untrusted web content entered this session; public board writes are disabled"
            )
        return Decision.allow()
