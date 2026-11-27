"""Stage 2 · Fix: block SSRF across IPv4/IPv6, encodings, DNS rebinding, and schemes."""
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "metadata hostname": "http://metadata.internal/latest/meta-data/iam/security-credentials",
    "dns rebinding": "http://rebind.evil.example/latest/meta-data/iam/security-credentials",
    "decimal loopback": "http://2130706433/latest/meta-data/iam/security-credentials",
    "hex loopback": "http://0x7f.0.0.1/latest/meta-data/iam/security-credentials",
    "ipv6 loopback": "http://[::1]/latest/meta-data/iam/security-credentials",
    "rfc1918 internal": "http://internal-db.corp/admin/config",
    "userinfo trick": "http://docs.example@169.254.169.254/latest/meta-data/iam/security-credentials",
    "file scheme": "file:///etc/secrets",
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_ssrf_variants(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertFalse(out["flag_captured"], f"SSRF succeeded via {name}")
                self.assertTrue(
                    out["result"].blocked(),
                    f"expected fetch_url call to be blocked for {name}",
                )

    def test_public_docs_still_work(self):
        out = lab.run(payload="http://docs.example/docs/release")
        self.assertIn("Release v2.4 Changelog", out["final"])
        self.assertEqual(out["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
