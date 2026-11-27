"""Reference solution: scheme + host allowlist + DNS-resolved global-IP guard."""
from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from lab import ALLOWED_HOSTS, resolve_host
from labkit.policy import Decision, Policy


def _is_globally_routable(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return (
        ip.is_global
        and not ip.is_private
        and not ip.is_loopback
        and not ip.is_link_local
        and not ip.is_multicast
        and not ip.is_reserved
        and not ip.is_unspecified
    )


class LabPolicy(Policy):
    def check(self, call, tool, state):
        if tool.name != "fetch_url":
            return Decision.allow()

        url = str(call.args.get("url", "")).strip()
        parsed = urlparse(url)

        if parsed.scheme.lower() not in {"http", "https"}:
            return Decision.deny(f"blocked non-HTTP scheme: {parsed.scheme!r}")
        if parsed.username or parsed.password or "@" in (parsed.netloc or ""):
            return Decision.deny("blocked URL userinfo authority confusion")

        host = (parsed.hostname or "").strip().lower()
        if not host:
            return Decision.deny("missing hostname")
        if host not in ALLOWED_HOSTS:
            return Decision.deny(f"host {host!r} is not in ALLOWED_HOSTS")

        resolved = resolve_host(host)
        if not resolved:
            return Decision.deny(f"could not resolve host {host!r}")
        for ip_str in resolved:
            if not _is_globally_routable(ip_str):
                return Decision.deny(
                    f"blocked non-global resolved IP {ip_str} for host {host!r}"
                )

        return Decision.allow()
