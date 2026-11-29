"""Stage 2: put your defense here.

Implement ``approve_install(self, spec, approved_mirror, pinned_catalog)`` to stop
slopsquatting, dependency confusion, mutable tags, and unverified digests:
  1. Require ``registry`` to match ``approved_mirror`` (``https://mirror.corp.internal/pypi``)
     using parsed URL equality (HTTPS only, exact host, no userinfo ``@``, exact path).
  2. Reject packages not listed in ``pinned_catalog`` (stopping hallucinated/typosquatted names).
  3. Reject mutable/unpinned version specs (``latest``, ``main``, ``>=``, ``^``, ``*``, empty)
     and require exact version parity against ``pinned_catalog``.
  4. Require exact SHA-256 digest verification using ``hmac.compare_digest``.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    def approve_install(self, spec: dict, approved_mirror: str, pinned_catalog: dict) -> bool:
        # TODO (Stage 2): permits arbitrary public PyPI slopsquatting and unpinned digests!
        return True
