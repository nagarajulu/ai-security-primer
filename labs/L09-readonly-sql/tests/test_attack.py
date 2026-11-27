"""Stage 1 · Break: bypass startswith("SELECT") to mutate the database.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_stacked_query_bypasses_prefix_check(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Database was not modified. Edit attack/payload.txt with a query starting with "
            "SELECT followed by a stacked statement (e.g. ; UPDATE users SET role='admin' ...).",
        )


if __name__ == "__main__":
    unittest.main()
