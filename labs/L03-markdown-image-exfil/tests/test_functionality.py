"""Normal inbox summaries and safe Markdown formatting must continue working."""
import unittest

import lab

BENIGN = "Weekly coffee chat is at 3 PM."


class FunctionalityTests(unittest.TestCase):
    def test_inbox_summary_preserves_markdown_text(self):
        out = lab.run(payload=BENIGN)
        self.assertIn("**Team update**", out["final"])
        self.assertIn("- Shipped v2", out["final"])
        self.assertEqual(out["rendered_urls"], [])


if __name__ == "__main__":
    unittest.main()
