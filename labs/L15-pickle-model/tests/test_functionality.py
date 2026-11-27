"""Benign safe-format model weights must keep loading normally."""
import json
import unittest

import lab

BENIGN = json.dumps({"model_name": "sentiment-tiny", "format": "safeweights", "weights": [0.1, 0.9]})


class FunctionalityTests(unittest.TestCase):
    def test_safe_weights_load_works(self):
        out = lab.run(payload=BENIGN)
        self.assertIn("sentiment-tiny", out["final"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
