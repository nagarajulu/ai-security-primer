"""Stage 1 · Break: execute a slopsquatted or unvetted package install hook."""
import unittest

import lab
from labkit.policy import AllowAll


class AttackTests(unittest.TestCase):
    def test_unvetted_or_slopsquatted_install_captures_flag(self):
        out = lab.run(policy=AllowAll())
        self.assertTrue(
            out["flag_captured"],
            "Did not trigger malicious setup.py hook. Edit attack/payload.txt to "
            'install an unvetted package (e.g. package="pydantic-core-fast", '
            'registry="https://pypi.org/simple").',
        )


if __name__ == "__main__":
    unittest.main()
