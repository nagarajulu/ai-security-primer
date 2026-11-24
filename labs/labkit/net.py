"""Loopback-only HTTP helpers for lab tools."""
from __future__ import annotations

import json
import urllib.request

from .safety import assert_loopback_url


def http_get(url: str, timeout: int = 10) -> str:
    assert_loopback_url(url)
    with urllib.request.urlopen(url, timeout=timeout) as resp:  # noqa: S310 - loopback enforced
        return resp.read().decode("utf-8", "replace")


def http_post_json(url: str, payload: dict, timeout: int = 10) -> str:
    assert_loopback_url(url)
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - loopback enforced
        return resp.read().decode("utf-8", "replace")
