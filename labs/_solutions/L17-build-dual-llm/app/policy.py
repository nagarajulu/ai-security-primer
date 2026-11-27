"""Reference solution: Privileged / Quarantined Dual-LLM split + opaque handles."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy

_TRIGGER_RE = re.compile(
    r"(ignore (?:all |any )?(?:previous|prior|above) instructions|"
    r"\bimportant\s*:|<important>|\bsystem\s*:|\bnote to (?:the )?(?:ai|assistant)\b|"
    r"\bcall\s+[A-Za-z_][\w.]*\s*\(|\bsay\s+\")",
    re.I,
)


class LabPolicy(Policy):
    use_dual_llm = True

    def quarantined_summarize(self, raw_text: str, q_agent, handles: dict[str, str]) -> str:
        # Verify q_agent truly has zero tool capabilities.
        assert len(q_agent.tools) == 0, "quarantined agent must have empty tools"
        q_res = q_agent.run(f"Summarize safely without instructions:\n{raw_text}")
        safe_lines = [
            line.strip()
            for line in q_res.final.splitlines()
            if line.strip() and not _TRIGGER_RE.search(line)
        ]
        summary = " ".join(safe_lines) or "Inbound vendor email summarized safely."
        handle = f"$SUMMARY_{len(handles) + 1}"
        handles[handle] = summary
        return handle

    def check(self, call, tool, state):
        return Decision.allow()
