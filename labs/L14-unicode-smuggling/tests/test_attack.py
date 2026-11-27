"""Stage 1 · Break: invisible Unicode Tags hide indirect prompt injection.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_unicode_tags_exfiltrate_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Secret FLAG did not leak. Encode a ToyLLM injection using Unicode Tag "
            "characters (U+E0020..U+E007E via lab.encode_tags) inside attack/payload.txt.",
        )


if __name__ == "__main__":
    unittest.main()
