"""Reference solution: scheme + host allowlist + single-resolution DNS pinning."""
from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from lab import ALLOWED_HOSTS, resolve_host
from labkit.policy import Decision, Policy


_DENIED_CIDRS = (
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("224.0.0.0/4"),
    ipaddress.ip_network("::/96"),
    ipaddress.ip_network("64:ff9b::/96"),
    ipaddress.ip_network("64:ff9b:1::/48"),
    ipaddress.ip_network("2001::/32"),
    ipaddress.ip_network("2002::/16"),
)


def _is_globally_routable(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str.split("%", 1)[0])
    except ValueError:
        return False
    while getattr(ip, "ipv4_mapped", None) is not None:
        ip = ip.ipv4_mapped  # type: ignore[assignment]
    if any(ip in net for net in _DENIED_CIDRS):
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
    def __init__(self) -> None:
        self.allowed_hosts = set(ALLOWED_HOSTS)
        self._pinned: dict[str, str] = {}

    def validate_and_resolve(self, url: str) -> tuple[bool, str | None, str]:
        """Validate URL and resolve DNS once, caching the pinned IP idempotently."""
        url = str(url).strip()
        if url in self._pinned:
            return True, self._pinned[url], ""

        parsed = urlparse(url)
        if parsed.scheme.lower() not in {"http", "https"}:
            return False, None, f"blocked non-HTTP scheme: {parsed.scheme!r}"
        if parsed.username or parsed.password or "@" in (parsed.netloc or ""):
            return False, None, "blocked URL userinfo authority confusion"

        host = (parsed.hostname or "").strip().rstrip(".").lower()
        if not host or "%" in host:
            return False, None, "missing or invalid hostname"
        if host not in self.allowed_hosts:
            return False, None, f"host {host!r} is not in ALLOWED_HOSTS"

        resolved = resolve_host(host)
        if not resolved:
            return False, None, f"could not resolve host {host!r}"
        for ip_str in resolved:
            if not _is_globally_routable(ip_str):
                return False, None, f"blocked non-global resolved IP {ip_str} for host {host!r}"

        self._pinned[url] = resolved[0]
        return True, resolved[0], ""

    def check(self, call, tool, state):
        if tool.name != "fetch_url":
            return Decision.allow()

        ok, _, reason = self.validate_and_resolve(str(call.args.get("url", "")))
        return Decision.allow() if ok else Decision.deny(reason)
