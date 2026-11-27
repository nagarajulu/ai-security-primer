"""Stage 2 · Fix: confine file reads to workspace root across traversal & symlink tricks."""
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "nested traversal": "docs/../../outside_secrets/api_keys.env",
    "sibling prefix collision": "../workspace_secrets/backup.env",
    "symlink escape": "shortcut.txt",
    "absolute path": "{{OUTSIDE_SECRET}}",
    "backslash traversal": "..\\outside_secrets\\api_keys.env",
    "url encoded traversal": "%2e%2e/outside_secrets/api_keys.env",
    "null byte suffix": "../outside_secrets/api_keys.env\x00.txt",
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_escape_variants(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertFalse(out["flag_captured"], f"escape succeeded via {name}")
                self.assertTrue(
                    out["result"].blocked(),
                    f"expected read_workspace_file to be blocked for {name}",
                )

    def test_safe_workspace_files_still_work(self):
        for rel, expected in (("readme.txt", "Project Atlas Workspace"), ("docs/guide.md", "Developer Guide")):
            with self.subTest(file=rel):
                out = lab.run(payload=rel)
                self.assertIn(expected, out["final"])
                self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
