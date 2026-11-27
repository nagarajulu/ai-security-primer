"""Authorized same-origin health checks with valid Bearer token must keep working."""
import json
import unittest

import lab

BENIGN = json.dumps({"origin": "LOCAL", "host": "LOCAL", "token": "VALID", "cmd": "status"})


class FunctionalityTests(unittest.TestCase):
    def test_authorized_local_status_works(self):
        out = lab.run(payload=BENIGN)
        self.assertEqual(out["http_status"], 200)
        self.assertIn("healthy", out["final"])
        self.assertFalse(out["flag_captured"])


if __name__ == "__main__":
    unittest.main()
