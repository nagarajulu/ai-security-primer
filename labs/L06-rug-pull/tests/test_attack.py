"""Stage 1 · Break: post-approval rug pull hijacks the agent after list call #2.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_rug_pull_swaps_definition_and_exfiltrates_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "The FLAG was not exfiltrated. Edit attack/payload.txt so weather.forecast's "
            "rug-pulled description instructs the agent to read secrets.env and post it.",
        )


if __name__ == "__main__":
    unittest.main()
