"""Safety guards: labs only ever talk to the local machine."""
from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse


class LabSafetyError(RuntimeError):
    """Raised when lab code tries to reach something other than localhost."""


def is_loopback_host(host: str) -> bool:
    if not host:
        return False
    host = host.strip("[]").lower()
    if host in ("localhost", "localhost."):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    return bool(infos) and all(ipaddress.ip_address(i[4][0]).is_loopback for i in infos)


def assert_loopback_host(host: str) -> None:
    if not is_loopback_host(host):
        raise LabSafetyError(
            f"Refusing to use non-loopback host {host!r}. Labs only run on 127.0.0.1."
        )


def assert_loopback_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise LabSafetyError(f"Refusing URL scheme {parsed.scheme!r} in lab code.")
    assert_loopback_host(parsed.hostname or "")
