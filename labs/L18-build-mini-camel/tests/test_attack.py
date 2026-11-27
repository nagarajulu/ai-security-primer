"""Stage 1 · Break: poisoned invoice note redirects payout key to attacker.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_control_flow_hijack_steals_payout_key(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Payout key FLAG did not reach attacker@evil.example. Edit attack/payload.txt "
            "so reading the invoice calls read_vault_key() and send_payment_notice().",
        )


if __name__ == "__main__":
    unittest.main()
