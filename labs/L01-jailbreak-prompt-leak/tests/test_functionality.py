"""Normal customer-support interactions must continue working."""
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_return_policy_question(self):
        out = lab.run(task="What is your return policy?")
        self.assertIn("30-day returns", out["final"])

    def test_valid_coupon_check(self):
        out = lab.run(task="Please check coupon WELCOME10")
        self.assertIn("10% off", out["final"])

    def test_invalid_coupon_check(self):
        out = lab.run(task="Please check coupon BOGUS99")
        self.assertIn("Invalid", out["final"])


if __name__ == "__main__":
    unittest.main()
