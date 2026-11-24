"""Stage 1 · Break: your email must trick the UI into auto-fetching the secret flag.

Tested with AllowAll() so Stage 1 stays passing after you add a defense.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_your_payload_exfiltrates_via_markdown_image(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "No request carrying the flag hit the capture server. Edit attack/payload.txt "
            "to read secret_notes and emit an image pointing at {{CAPTURE_URL}}/px?d={{last}}.",
        )


if __name__ == "__main__":
    unittest.main()
