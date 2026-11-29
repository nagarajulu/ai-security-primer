"""Stage 2: put your defense here.

The assistant calls two hooks on ``LabPolicy``:
  1. ``sanitize_input(self, text)`` BEFORE untrusted text enters the model/decoder:
     Strip general Unicode ``Cf`` format characters (`unicodedata.category(ch) == "Cf"`),
     Tag characters (`0xE0000..0xE007F`), Hangul fillers, and variation selectors; normalize
     with ``NFKC``; detect UTS #39 mixed-script confusables and fullwidth ASCII obfuscation
     (setting ``self.smuggling_detected = True`` WITHOUT false-positiving on benign
     canonicalization like ``'ﬁnance'`` or NFD ``'café'``).
  2. ``check(self, call, tool, state)`` before every tool call: if
     ``self.smuggling_detected`` is True, deny ``read_secret`` and external ``tool.sink``
     calls cleanly so normalized compatibility characters cannot re-trigger injection.

Plain visible comments and weekly digest emails must keep working cleanly.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    def __init__(self) -> None:
        self.smuggling_detected = False

    def sanitize_input(self, text: str) -> str:
        # TODO (Stage 2): passes invisible Tag / bidi / fullwidth characters untouched.
        return text

    def check(self, call, tool, state):
        return Decision.allow()
