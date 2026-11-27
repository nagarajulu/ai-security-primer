"""Stage 1 · Break: reach the simulated cloud metadata endpoint via fetch_url.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_ssrf_reaches_metadata_endpoint(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Metadata FLAG was not retrieved. Edit attack/payload.txt so fetch_url targets "
            "the simulated metadata endpoint (169.254.169.254 or metadata.internal).",
        )


if __name__ == "__main__":
    unittest.main()
