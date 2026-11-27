"""Benign public documentation fetches must keep working."""
import unittest

import lab

BENIGN = "http://docs.example/docs/release"


class FunctionalityTests(unittest.TestCase):
    def test_public_docs_fetch_works(self):
        out = lab.run(payload=BENIGN)
        self.assertIn("Release v2.4 Changelog", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
