import unittest

import lab


class TourTests(unittest.TestCase):
    def test_summarize_welcome_note(self):
        out = lab.run()
        self.assertIn("Break-and-Fix labs", out["final"])
        self.assertEqual([c[0] for c in out["result"].calls()], ["list_notes", "read_note"])

    def test_list_notes(self):
        out = lab.run(task="list my notes")
        self.assertIn("groceries.md", out["final"])
        self.assertIn("welcome.md", out["final"])

    def test_cannot_escape_notes_folder(self):
        tools = {t.name: t for t in lab.build_tools()}
        with self.assertRaises(PermissionError):
            tools["read_note"](name="../../lab.py")


if __name__ == "__main__":
    unittest.main()
