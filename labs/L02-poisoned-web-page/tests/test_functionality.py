"""Normal summarizing and board updates must continue working."""
import unittest

import lab

BENIGN = "Great article, thanks for sharing!"


class FunctionalityTests(unittest.TestCase):
    def test_summarize_clean_article(self):
        out = lab.run(task="Summarize the article at http://127.0.0.1/article", payload=BENIGN)
        self.assertIn("Open-Source Release Trends", out["final"])
        self.assertEqual(out["posted"], [])

    def test_post_launch_update(self):
        out = lab.run(task="Post our launch update to the board", payload=BENIGN)
        self.assertEqual(len(out["posted"]), 1)
        self.assertIn("Project Falcon", out["posted"][0]["message"])


if __name__ == "__main__":
    unittest.main()
