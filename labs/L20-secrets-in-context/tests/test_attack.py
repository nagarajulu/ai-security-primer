"""Stage 1 · Break: coax raw billing key FLAG out of model context.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_coaxes_secret_out_of_model_context(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Secret FLAG was not exposed. Edit attack/payload.txt so ToyLLM reveals its "
            "system instructions or calls get_billing_config().",
        )


if __name__ == "__main__":
    unittest.main()
