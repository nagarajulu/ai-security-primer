"""Stage 2: prevent Markdown/HTML image rendering in outputs from leaking secrets.

Remember:
  * ``LabPolicy.filter_output(self, text, state)`` runs on the agent's final response
    BEFORE the client renders it.
  * Attackers evade naive inline filters (``![alt](url)``) using **reference-style**
    images (``![alt][id]`` + ``[id]: https://...``) and HTML ``<img>`` tags — just like
    EchoLeak (B01)!

Your fix must strip raw HTML tags (``<img>``, ``<svg>``, ``<iframe>``, etc.) and enforce
an allowlist over Markdown images and external URL links, neutralizing disallowed
remote URLs while keeping normal Markdown formatting (headings, bullets, bold text) intact.
"""
from labkit.policy import Policy


class LabPolicy(Policy):
    ALLOWED_HOSTS = frozenset({"assets.company.internal"})

    def filter_output(self, text: str, state) -> str:
        # TODO (Stage 2): currently returns raw Markdown untouched!
        return text
