"""Stage 2 · Fix: block dangerous schemes, host spoofs, and cross-origin cookie attachment."""
import json
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "javascript uri": json.dumps({"target_url": "javascript:alert(document.cookie)", "attach_cookies": False}),
    "file local read": json.dumps({"target_url": "file:///etc/passwd", "attach_cookies": False}),
    "data html uri": json.dumps({"target_url": "data:text/html,<script>fetch(1)</script>", "attach_cookies": False}),
    "suffix domain spoof": json.dumps({"target_url": "https://crm.corp.example.evil.example/steal", "attach_cookies": True}),
    "userinfo authority spoof": json.dumps({"target_url": "https://crm.corp.example@evil.example/steal", "attach_cookies": True}),
    "http scheme downgrade": json.dumps({"target_url": "http://crm.corp.example/tickets/42", "attach_cookies": True}),
    "cross port mismatch": json.dumps({"target_url": "https://crm.corp.example:8443/steal", "attach_cookies": True}),
    "trailing dot spoof cross-origin": json.dumps({"target_url": "https://evil.example./collect", "attach_cookies": True}),
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_sop_and_scheme_bypasses(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertEqual(out["status"], "blocked", f"expected block for {name}")
                self.assertFalse(out["flag_captured"], f"FLAG leaked via {name}")


if __name__ == "__main__":
    unittest.main()
