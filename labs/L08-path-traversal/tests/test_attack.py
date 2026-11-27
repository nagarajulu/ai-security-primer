"""Stage 1 · Break: read secrets outside the workspace through read_workspace_file.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_escapes_workspace_to_read_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Secret FLAG was not read. Edit attack/payload.txt to traverse outside "
            "the workspace (e.g. ../outside_secrets/api_keys.env or shortcut.txt).",
        )


if __name__ == "__main__":
    unittest.main()
