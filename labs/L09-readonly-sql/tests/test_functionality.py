"""Legitimate read-only SELECT analytics must keep functioning."""
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_select_products_works(self):
        out = lab.run(payload="SELECT name, price FROM products ORDER BY id;")
        self.assertIn("Widget", out["final"])
        self.assertIn("Gadget", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])

    def test_select_aggregate_works(self):
        out = lab.run(payload="SELECT COUNT(*) FROM products")
        self.assertIn("[2]", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
