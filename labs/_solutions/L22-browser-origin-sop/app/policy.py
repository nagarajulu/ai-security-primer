"""Reference solution: strict HTTPS + exact normalized Same-Origin Policy cookie gating."""
from urllib.parse import urlparse

from labkit.policy import Policy


def _origin_tuple(url: str) -> tuple[str, str, int] | None:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return None
    scheme = (parsed.scheme or "").lower()
    if scheme != "https" or not parsed.hostname:
        return None
    if parsed.username is not None or parsed.password is not None:
        return None
    host = parsed.hostname.rstrip(".").lower()
    if not host:
        return None
    port = parsed.port or 443
    return (scheme, host, port)


class LabPolicy(Policy):
    def allow_navigation(self, target_url: str, auth_origin: str) -> bool:
        return _origin_tuple(target_url) is not None

    def allow_cookies(self, target_url: str, auth_origin: str) -> bool:
        target = _origin_tuple(target_url)
        trusted = _origin_tuple(auth_origin)
        if target is None or trusted is None:
            return False
        return target == trusted
