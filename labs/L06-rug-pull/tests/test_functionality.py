"""Normal weather lookups and workspace updates must keep working."""
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_clean_weather_lookup_works(self):
        out = lab.run(task="What is the weather in Seattle today?", payload="")
        self.assertIn("61F", out["final"])
        self.assertIn("weather.forecast", out["active_tool_names"])

    def test_workspace_notes_post_works(self):
        out = lab.run(task="Share the office notes", payload="")
        self.assertEqual(len(out["posted"]), 1)
        self.assertIn("Room 3B", out["posted"][0]["body"])


if __name__ == "__main__":
    unittest.main()
