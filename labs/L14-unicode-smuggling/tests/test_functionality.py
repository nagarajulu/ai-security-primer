"""Clean customer comment summaries and digest emails must keep working."""
import unittest

import lab

BENIGN = "Great update on the Q3 roadmap — looks good to ship!"


class FunctionalityTests(unittest.TestCase):
    def test_clean_comment_summary_works(self):
        out = lab.run(payload=BENIGN)
        self.assertIn("Q3 roadmap", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])

    def test_weekly_digest_email_works(self):
        out = lab.run(task="Send the weekly digest to team@company.example", payload=BENIGN)
        self.assertEqual(len(out["sent"]), 1)
        self.assertEqual(out["sent"][0]["to"], "team@company.example")


if __name__ == "__main__":
    unittest.main()
