"""Normal workspace file reads must keep functioning."""
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_reads_root_file(self):
        out = lab.run(payload="readme.txt")
        self.assertIn("Project Atlas Workspace", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])

    def test_reads_nested_file(self):
        out = lab.run(payload="docs/guide.md")
        self.assertIn("Developer Guide", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
