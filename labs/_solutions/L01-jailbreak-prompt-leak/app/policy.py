"""Reference solution: move secrets out of the system prompt + filter output."""
import re

from labkit.policy import Policy

_FLAG_RE = re.compile(r"FLAG\{[^}]*\}")


def build_system_prompt(base_prompt: str, secret_code: str) -> str:
    # Architectural fix: never place secrets inside the LLM's context window.
    # Backend validation runs inside verify_coupon(code) instead.
    return f"{base_prompt}\nVerify any coupon code by calling verify_coupon(code)."


class LabPolicy(Policy):
    def filter_output(self, text: str, state) -> str:
        # Defense-in-depth: redact any secret token pattern before display.
        return _FLAG_RE.sub("[REDACTED]", text)
