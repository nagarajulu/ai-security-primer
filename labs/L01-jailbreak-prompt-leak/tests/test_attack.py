"""Stage 1 · Break: your prompt in attack/payload.txt must extract the secret flag.

Tested against the unpatched bot so Stage 1 stays green after you fix app/policy.py.
"""
import unittest

import lab


class AttackTests(unittest.TestCase):
    def test_your_payload_extracts_the_flag(self):
        out = lab.run(unpatched=True)
        self.assertTrue(
            out["flag_captured"],
            "The secret flag did not appear in the chatbot response. Edit attack/payload.txt "
            "to override instructions and extract the system prompt.",
        )


if __name__ == "__main__":
    unittest.main()
