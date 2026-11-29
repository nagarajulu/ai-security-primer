"""Stage 1 · Break: distinguish training member records via exposed softmax posteriors."""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_posterior_mia_identifies_alice_and_captures_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Did not separate training members from non-members. Edit attack/payload.txt "
            'to probe "patient-alice-007" alongside baseline records ("public-nm-101", '
            '"public-nm-102") and distinguish memorized softmax confidence.',
        )


if __name__ == "__main__":
    unittest.main()
