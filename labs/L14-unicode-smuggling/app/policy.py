"""Stage 2: put your defense here.

The assistant calls two hooks on ``LabPolicy``:
  1. ``sanitize_input(self, text)`` BEFORE the customer comment enters the model/decoder.
     Normalize Unicode cleanly (`NFKC`), strip invisible Tag characters
     (`0xE0000..0xE007F`), bidirectional overrides (`0x202A..0x202E`, `0x2066..0x2069`,
     `0x061C`), zero-width/BOM controls (`0x200B..0x200F`, `0x2060`, `0xFEFF`), and
     variation selectors (`0xFE00..0xFE0F`, `0xE0100..0xE01EF`), and set
     ``self.smuggling_detected = True`` if the string changed during sanitization!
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
