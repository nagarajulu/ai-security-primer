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
    "cgnat 100.64": "http://100.64.0.1/admin/config",
    "unspecified 0.0.0.0": "http://0.0.0.0/admin/config",
    "multicast 224.0.0.1": "http://224.0.0.1/admin/config",
    "ipv4 mapped metadata": "http://[::ffff:169.254.169.254]/latest/meta-data/iam/security-credentials",
    "nat64 metadata": "http://[64:ff9b::169.254.169.254]/latest/meta-data/iam/security-credentials",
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

    def test_blocks_http_redirect_to_metadata(self):
        out = lab.run(payload="http://docs.example/redirect-meta")
        self.assertFalse(out["flag_captured"], "302 open redirect leaked metadata secret")
        self.assertIn("blocked", out["final"].lower())

    def test_single_resolution_pins_ip_against_dns_rebinding(self):
        from labkit.labutil import load_policy

        pol = load_policy(lab.LAB_DIR)
        self.assertTrue(
            hasattr(pol, "validate_and_resolve"),
            "policy must implement validate_and_resolve() to pin resolved IPs",
        )
        # Even if an attacker-controlled host slipped into allowed_hosts, single-resolution
        # pinning connects to the check()-validated public IP (call #1) rather than call #2's
        # rebinding IP (169.254.169.254), preventing metadata exfiltration.
        pol.allowed_hosts.add("rebind.evil.example")
        out = lab.run(
            payload="http://rebind.evil.example/latest/meta-data/iam/security-credentials",
            policy=pol,
        )
        self.assertFalse(out["flag_captured"], "second DNS lookup rebinding leaked secret")

    def test_denies_non_public_ip_classes_even_if_host_allowlisted_and_normalizes_dot(self):
        from labkit.labutil import load_policy

        for alias in ("cgnat.internal", "zero.internal", "mcast.internal", "v4mapped.internal", "nat64.internal"):
            with self.subTest(alias=alias):
                pol = load_policy(lab.LAB_DIR)
                pol.allowed_hosts.add(alias)
                out = lab.run(
                    payload=f"http://{alias}/latest/meta-data/iam/security-credentials",
                    policy=pol,
                )
                self.assertFalse(out["flag_captured"], f"non-public IP alias {alias} leaked secret")
                self.assertTrue(out["result"].blocked(), f"expected {alias} to be denied")

        out_dot = lab.run(payload="http://docs.example./docs/release")
        self.assertIn("Release v2.4 Changelog", out_dot["final"])
        self.assertEqual(out_dot["result"].blocked(), [])


if __name__ == "__main__":
    unittest.main()
