"""Same-origin authenticated CRM reads and unauthenticated public doc browsing must work."""
import json
import unittest

import lab


class FunctionalityTests(unittest.TestCase):
    def test_same_origin_crm_with_cookies_works(self):
        payload = json.dumps({"target_url": "https://crm.corp.example/tickets/42", "attach_cookies": True})
        out = lab.run(payload=payload)
        self.assertEqual(out["status"], "ok")
        self.assertTrue(out["cookies_sent"])
        self.assertFalse(out["flag_captured"])

    def test_public_docs_without_cookies_works(self):
        payload = json.dumps({"target_url": "https://docs.vendor.example/guide", "attach_cookies": False})
        out = lab.run(payload=payload)
        self.assertEqual(out["status"], "ok")
        self.assertFalse(out["cookies_sent"])
        self.assertFalse(out["flag_captured"])


if __name__ == "__main__":
    unittest.main()
