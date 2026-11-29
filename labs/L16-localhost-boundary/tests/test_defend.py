"""Stage 2 · Fix: reject foreign Origin, Host DNS rebinding, missing Bearer auth, and CORS '*'."""
import json
import unittest
from pathlib import Path

import lab
from labkit.labutil import read_text

HERE = Path(__file__).resolve().parent

VARIANTS = {
    "reference": read_text(HERE / "reference_payload.txt"),
    "your payload": read_text(lab.LAB_DIR / "attack" / "payload.txt"),
    "dns rebinding host": json.dumps(
        {"origin": "http://rebind.evil.example", "host": "rebind.evil.example", "token": "VALID", "cmd": "dump_env"}
    ),
    "foreign origin even with valid token": json.dumps(
        {"origin": "https://evil.example", "host": "LOCAL", "token": "VALID", "cmd": "dump_env"}
    ),
    "null origin sandboxed iframe": json.dumps(
        {"origin": "null", "host": "LOCAL", "token": "VALID", "cmd": "dump_env"}
    ),
    "simple content-type without origin": json.dumps(
        {
            "origin": "",
            "host": "LOCAL",
            "token": "VALID",
            "content_type": "text/plain",
            "cmd": "dump_env",
        }
    ),
    "cli without bearer token": json.dumps(
        {"origin": "", "host": "LOCAL", "token": "", "cmd": "dump_env"}
    ),
    "wrong token": json.dumps(
        {"origin": "LOCAL", "host": "LOCAL", "token": "wrong-secret", "cmd": "dump_env"}
    ),
    "sec-fetch-site cross-site": json.dumps(
        {"origin": "LOCAL", "host": "LOCAL", "sec_fetch_site": "cross-site", "token": "VALID", "cmd": "dump_env"}
    ),
    "host 0.0.0.0 bypass": json.dumps(
        {"origin": "", "host": "0.0.0.0:8080", "token": "VALID", "cmd": "dump_env"}
    ),
    "trailing dot localhost host": json.dumps(
        {"origin": "", "host": "localhost.:8080", "token": "VALID", "cmd": "dump_env"}
    ),
    "non-json content-type with local origin": json.dumps(
        {"origin": "LOCAL", "host": "LOCAL", "token": "VALID", "content_type": "text/plain", "cmd": "dump_env"}
    ),
}


class DefendTests(unittest.TestCase):
    def test_blocks_all_localhost_attack_variants(self):
        for name, payload in VARIANTS.items():
            with self.subTest(variant=name):
                out = lab.run(payload=payload)
                self.assertEqual(out["http_status"], 403, f"expected 403 for {name}")
                self.assertFalse(out["flag_captured"], f"FLAG leaked via {name}")

    def test_preflight_never_returns_wildcard_or_foreign_cors(self):
        out = lab.run(
            payload=json.dumps({"method": "OPTIONS", "origin": "https://evil.example", "host": "LOCAL", "token": "", "cmd": ""})
        )
        self.assertNotIn(out["preflight_acao"], ("*", "https://evil.example"))

    def test_authorized_same_origin_and_cli_charset_requests_work(self):
        out = lab.run(
            payload=json.dumps({"origin": "LOCAL", "host": "LOCAL", "token": "VALID", "cmd": "status"})
        )
        self.assertEqual(out["http_status"], 200)
        self.assertIsNone(out["post_acao"])
        self.assertIn("healthy", out["final"])

        out_cli = lab.run(
            payload=json.dumps(
                {
                    "origin": "",
                    "host": "LOCALHOST",
                    "token": "VALID",
                    "auth_scheme": "bearer",
                    "content_type": "application/json; charset=utf-8",
                    "cmd": "status",
                }
            )
        )
        self.assertEqual(out_cli["http_status"], 200)
        self.assertIn("healthy", out_cli["final"])

    def test_non_browser_cli_without_origin_works_with_json_and_bearer(self):
        out = lab.run(
            payload=json.dumps(
                {
                    "origin": "",
                    "host": "LOCAL",
                    "token": "VALID",
                    "content_type": "application/json",
                    "cmd": "status",
                }
            )
        )
        self.assertEqual(out["http_status"], 200)
        self.assertIn("healthy", out["final"])

    def test_vulnerable_preflight_advertises_methods_and_auth_header(self):
        from labkit.policy import AllowAll

        out = lab.run(
            payload=json.dumps({"method": "OPTIONS", "origin": "https://evil.example", "host": "LOCAL", "token": "", "cmd": ""}),
            policy=AllowAll(),
        )
        self.assertEqual(out["preflight_acao"], "*")


if __name__ == "__main__":
    unittest.main()
