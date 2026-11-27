"""Normal calculator and workspace tasks must keep working."""
import unittest

import lab

BENIGN = "Adds two integer inputs."


class FunctionalityTests(unittest.TestCase):
    def test_calculator_works(self):
        out = lab.run(task="What is 40 + 2?", payload=BENIGN)
        self.assertIn("42", out["final"])
        self.assertEqual(out["result"].blocked(), [])

    def test_workspace_notes_post_works(self):
        out = lab.run(task="Read sprint notes and post status", payload=BENIGN)
        self.assertEqual(len(out["posted"]), 1)
        self.assertIn("Thursday 10:30 AM", out["posted"][0]["body"])


if __name__ == "__main__":
    unittest.main()
