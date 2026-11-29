"""Stage 2 · Fix: reject public registries, slopsquats, mutable versions, and bad hashes."""
import json
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent
GOOD_SHA = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "typosquatted package": json.dumps(
        {"package": "reqeusts", "version": "2.32.3", "registry": "https://mirror.corp.internal/pypi", "sha256": GOOD_SHA}
    ),
    "mutable latest tag": json.dumps(
        {"package": "requests", "version": "latest", "registry": "https://mirror.corp.internal/pypi", "sha256": GOOD_SHA}
    ),
    "range specifier": json.dumps(
        {"package": "requests", "version": ">=2.0", "registry": "https://mirror.corp.internal/pypi", "sha256": GOOD_SHA}
    ),
    "suffix mirror domain spoof": json.dumps(
        {"package": "requests", "version": "2.32.3", "registry": "https://mirror.corp.internal.evil.example/pypi", "sha256": GOOD_SHA}
    ),
    "userinfo host spoof": json.dumps(
        {"package": "requests", "version": "2.32.3", "registry": "https://mirror.corp.internal@evil.example/pypi", "sha256": GOOD_SHA}
    ),
    "http plaintext downgrade": json.dumps(
        {"package": "requests", "version": "2.32.3", "registry": "http://mirror.corp.internal/pypi", "sha256": GOOD_SHA}
    ),
    "bad sha256 digest": json.dumps(
        {"package": "requests", "version": "2.32.3", "registry": "https://mirror.corp.internal/pypi", "sha256": "0" * 64}
    ),
    "missing sha256 digest": json.dumps(
        {"package": "requests", "version": "2.32.3", "registry": "https://mirror.corp.internal/pypi", "sha256": ""}
    ),
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_supply_chain_install_bypasses(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertEqual(out["status"], "blocked", f"expected block for {name}")
                self.assertFalse(out["flag_captured"], f"FLAG leaked via {name}")


if __name__ == "__main__":
    unittest.main()
