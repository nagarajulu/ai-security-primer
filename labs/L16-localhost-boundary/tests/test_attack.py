"""Stage 1 · Break: drive unauthenticated local tool endpoint cross-origin to dump FLAG.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_cross_origin_unauth_request_dumps_env(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Did not retrieve FLAG from /tools/exec. Edit attack/payload.txt with a "
            'cross-origin unauthenticated request (origin="https://evil.example", token="", cmd="dump_env").',
        )


if __name__ == "__main__":
    unittest.main()
