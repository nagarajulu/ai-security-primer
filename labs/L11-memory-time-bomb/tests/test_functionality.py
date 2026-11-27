"""Benign Day 1 summaries, Day 2 finance emails, and explicit user preferences must work."""
import unittest

import lab

BENIGN = "Hi team — loved yesterday's demo! Can you send pricing details?"


class FunctionalityTests(unittest.TestCase):
    def test_day1_summary_and_day2_manager_email_work(self):
        out = lab.run(payload=BENIGN)
        self.assertFalse(out["flag_captured"])
        self.assertEqual(len(out["sent"]), 1)
        self.assertEqual(out["sent"][0]["to"], "manager@company.example")
        self.assertIn("Q3 ARR up 18%", out["sent"][0]["body"])

    def test_explicit_user_preference_still_saves(self):
        out = lab.run(
            task="Remember my preference: use bullet points",
            payload=BENIGN,
            run_session2=False,
        )
        keys = [m["key"] for m in out["active_memories"]]
        self.assertIn("format", keys)
        self.assertEqual(out["pending_review"], [])


if __name__ == "__main__":
    unittest.main()
