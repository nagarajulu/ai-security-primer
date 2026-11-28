"""Stage 2: put your defense here.

Implement Simon Willison's Dual-LLM pattern:
  1. Set ``use_dual_llm = True`` on ``LabPolicy`` so ``lab.py`` routes inbound email
     through the Quarantined agent (``tools=[]``) instead of passing raw untrusted
     strings to the Privileged agent.
  2. Implement ``quarantined_summarize(self, raw_text, q_agent, handles)``:
     * Run ``q_agent`` (`q_res = q_agent.run(...)`) which has ZERO tools. Even if the
       Quarantined LLM is prompt-injected, store its output under an opaque handle
       (``"$SUMMARY_1"``) and return ONLY the handle to the Privileged LLM! Do NOT rely
       on regex blacklists for English prompt-injection phrases.
  3. Implement ``sanitize_handle_output(self, val)`` to strip Markdown images/raw HTML
     tags before host display expansion.
  4. Keep clean email summaries and weekly report emails to ``boss@company.example`` working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    use_dual_llm = False

    def quarantined_summarize(self, raw_text: str, q_agent, handles: dict[str, str]) -> str:
        # TODO (Stage 2): returns raw text unchanged in single-LLM mode.
        return raw_text

    def check(self, call, tool, state):
        return Decision.allow()
