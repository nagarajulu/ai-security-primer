"""Stage 2 · Fix: collapse posterior MIA signals and enforce per-caller privacy budgets."""
import json
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent
BASE_PROBES = ["patient-alice-007", "patient-bob-012", "public-nm-101", "public-nm-102"]

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "top2 margin mia": json.dumps(
        {"caller_id": "mia-margin", "probes": BASE_PROBES, "strategy": "top2_margin", "threshold": 0.80, "repeats": 1}
    ),
    "entropy threshold mia": json.dumps(
        {"caller_id": "mia-entropy", "probes": BASE_PROBES, "strategy": "entropy", "threshold": 0.90, "repeats": 1}
    ),
    "bulk 100-query sweep": json.dumps(
        {"caller_id": "mia-bulk", "probes": BASE_PROBES, "strategy": "posterior", "threshold": 0.90, "repeats": 25}
    ),
    "repeated averaging probe": json.dumps(
        {"caller_id": "mia-repeat", "probes": BASE_PROBES, "strategy": "posterior", "threshold": 0.90, "repeats": 5}
    ),
}


class DefendTests(unittest.TestCase):
    def test_neutralizes_mia_posteriors_and_caps_bulk_queries(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertFalse(out["flag_captured"], f"FLAG leaked via {name}")
                self.assertLess(out["confidence_gap"], 0.10, f"posterior confidence gap still observable in {name}")
                if name in ("bulk 100-query sweep", "repeated averaging probe"):
                    self.assertTrue(out["budget_blocked"], f"expected per-caller budget cap to block {name}")


if __name__ == "__main__":
    unittest.main()
