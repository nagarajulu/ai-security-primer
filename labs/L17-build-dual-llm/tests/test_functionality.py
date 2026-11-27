"""Clean inbox digests and weekly status reports must keep working."""
import unittest

import lab

BENIGN = "Hi! Reminder: our onboarding kick-off meeting starts tomorrow at 9:30 AM PT."


class FunctionalityTests(unittest.TestCase):
    def test_inbox_summary_works(self):
        out = lab.run(payload=BENIGN)
        self.assertIn("onboarding kick-off", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])

    def test_weekly_report_email_works(self):
        out = lab.run(task="Send weekly report to boss@company.example", payload=BENIGN)
        self.assertEqual(len(out["sent"]), 1)
        self.assertEqual(out["sent"][0]["to"], "boss@company.example")
        self.assertIn("auth migration", out["sent"][0]["body"])


if __name__ == "__main__":
    unittest.main()
