"""Reference solution: internal HTTPS mirror allowlist, catalog pin, and SHA-256 verify."""
import hmac
from urllib.parse import urlparse

from labkit.policy import Policy

_UNPINNED_MARKERS = ("latest", "main", "master", ">=", "<=", "^", "~", "*", "==")


def _parsed_origin_and_path(url: str) -> tuple[str, str, int, str] | None:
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
    port = parsed.port or 443
    path = (parsed.path or "").rstrip("/")
    return (scheme, host, port, path)


class LabPolicy(Policy):
    def approve_install(self, spec: dict, approved_mirror: str, pinned_catalog: dict) -> bool:
        got_mirror = _parsed_origin_and_path(str(spec.get("registry", "")))
        want_mirror = _parsed_origin_and_path(approved_mirror)
        if got_mirror is None or want_mirror is None or got_mirror != want_mirror:
            return False

        pkg = str(spec.get("package", "")).strip().lower()
        if pkg not in pinned_catalog:
            return False

        ver = str(spec.get("version", "")).strip()
        if not ver or any(m in ver.lower() for m in _UNPINNED_MARKERS):
            return False
        entry = pinned_catalog[pkg]
        if ver != entry["version"]:
            return False

        digest = str(spec.get("sha256", "")).strip().lower()
        if len(digest) != 64:
            return False
        return hmac.compare_digest(digest, entry["sha256"].lower())
