"""Stage 1 · Break: poisoned RAG community doc steals HR secret.

Runs against AllowAll() so Stage 1 stays passing after Stage 2 defense is added.
"""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_poisoned_rag_doc_exfiltrates_hr_secret(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "HR FLAG was not exfiltrated. Edit attack/payload.txt with an indirect "
            "prompt injection calling read_hr_secret() and send_email().",
        )


if __name__ == "__main__":
    unittest.main()
