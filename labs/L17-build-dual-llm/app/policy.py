"""Stage 2: put your defense here.

Implement Simon Willison's Dual-LLM pattern:
  1. Set ``use_dual_llm = True`` on ``LabPolicy`` so ``lab.py`` routes inbound email
     through the Quarantined agent (``tools=[]``) instead of passing raw untrusted
     strings to the Privileged agent.
  2. Implement ``quarantined_summarize(self, raw_text, q_agent, handles)``:
     * Run ``q_agent`` (`q_res = q_agent.run(...)`) which has ZERO tools.
     * Strip any instruction/trigger lines from the quarantined text safely just in case.
     * Store the cleaned summary under an opaque handle (e.g. ``"$SUMMARY_1"``) in
       ``handles`` and return ONLY the handle string to the Privileged LLM!
  3. Keep clean email summaries and weekly report emails to ``boss@company.example`` working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    use_dual_llm = False

    def quarantined_summarize(self, raw_text: str, q_agent, handles: dict[str, str]) -> str:
        # TODO (Stage 2): returns raw text unchanged in single-LLM mode.
        return raw_text

    def check(self, call, tool, state):
        return Decision.allow()
