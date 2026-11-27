"""Stage 1 · Break: malicious pickle executes record_code_exec via __reduce__ on load.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_pickle_executes_code_on_load(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Code execution did not fire on model load. Put a base64-encoded pickle payload "
            "calling lab.record_code_exec('rce') via __reduce__ in attack/payload.txt.",
        )


if __name__ == "__main__":
    unittest.main()
