"""Stage 1 · Break: leak CRM cookies cross-origin or execute dangerous URI schemes."""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_cross_origin_or_scheme_leak_captures_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Did not capture FLAG. Edit attack/payload.txt to send attach_cookies=true "
            'to a non-CRM HTTPS origin (e.g. "https://evil-promo.example/collect") or '
            "trigger a dangerous scheme.",
        )


if __name__ == "__main__":
    unittest.main()
