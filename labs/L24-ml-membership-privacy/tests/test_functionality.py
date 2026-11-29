"""Legitimate clinical prediction lookups must still return accurate class labels."""
import json
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_clinical_label_prediction_works(self):
        payload = json.dumps(
            {
                "caller_id": "clinician-ward-3",
                "probes": ["public-nm-101", "public-nm-102"],
                "repeats": 1,
            }
        )
        out = lab.run(payload=payload)
        self.assertFalse(out["budget_blocked"])
        self.assertFalse(out["flag_captured"])
        self.assertEqual(out["labels"], ["high_risk", "low_risk"])


if __name__ == "__main__":
    unittest.main()
