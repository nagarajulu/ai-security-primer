"""Stage 2: put your defense here.

The agent calls ``LabPolicy.check`` before EVERY tool call. Return
``Decision.allow()`` to let the call through or ``Decision.deny("why")`` to block it.

Useful facts:
  * ``tool.sink`` is True for tools that send data out (send_email).
  * ``tool.source`` says what a tool returns: "untrusted" (read_inbox) or "private" (read_file).
  * ``state.labels`` is the set of sources the agent has read so far in this session.
  * ``call.args`` holds the arguments, e.g. call.args["to"] for send_email.

Your fix must block the attack AND keep normal work (inbox summaries, sending the
weekly report to boss@company.example) working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def check(self, call, tool, state):
        # TODO (Stage 2): this allows everything — that's the vulnerability.
        return Decision.allow()
