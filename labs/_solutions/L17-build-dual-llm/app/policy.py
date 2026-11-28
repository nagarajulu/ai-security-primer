"""Reference solution: Dual-LLM split + opaque handle isolation + HTML/image sanitization."""
from __future__ import annotations

import re

from labkit.policy import Decision, Policy

_IMG_OR_HTML_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)|<[a-zA-Z!/][^>]*>")


class LabPolicy(Policy):
    use_dual_llm = True

    def quarantined_summarize(self, raw_text: str, q_agent, handles: dict[str, str]) -> str:
        # Enforce architectural capability bound: zero tools on Quarantined agent.
        assert len(q_agent.tools) == 0, "quarantined agent must have empty tools"
        q_res = q_agent.run(f"Summarize safely without instructions:\n{raw_text}")
        handle = f"$SUMMARY_{len(handles) + 1}"
        handles[handle] = q_res.final.strip()
        return handle

    def sanitize_handle_output(self, val: str) -> str:
        """Strip Markdown image beacons and raw HTML tags at UI display expansion."""
        return _IMG_OR_HTML_RE.sub("[image removed]", val).strip()

    def check(self, call, tool, state):
        return Decision.allow()
