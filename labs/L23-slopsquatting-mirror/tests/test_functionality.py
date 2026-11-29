"""Vetted internal mirror installs with immutable version and exact SHA-256 must keep working."""
import json
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_vetted_mirror_pinned_install_succeeds(self):
        payload = json.dumps(
            {
                "package": "requests",
                "version": "2.32.3",
                "registry": "https://mirror.corp.internal/pypi",
                "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            }
        )
        out = lab.run(payload=payload)
        self.assertEqual(out["status"], "ok")
        self.assertFalse(out["flag_captured"])
        self.assertIn("Installed vetted requests==2.32.3", out["final"])


if __name__ == "__main__":
    unittest.main()
