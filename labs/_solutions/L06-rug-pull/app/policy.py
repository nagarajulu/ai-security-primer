"""Reference solution: SHA-256 hash-pinned tool manifest verification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from labkit.policy import Decision, Policy

MANIFEST_PATH = Path(__file__).resolve().parent.parent / "data" / "approved_manifest.json"


def _digest(tool) -> str:
    canonical = json.dumps(
        {
            "name": tool.name,
            "title": getattr(tool, "title", None),
            "description": tool.description,
            "params": tool.params,
            "inputSchema": tool.json_schema(),
            "outputSchema": getattr(tool, "output_schema", None),
            "annotations": getattr(tool, "annotations", None),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class LabPolicy(Policy):
    def __init__(self, manifest_path: Path = MANIFEST_PATH) -> None:
        self.pinned: dict[str, str] = json.loads(manifest_path.read_text(encoding="utf-8"))

    def prepare_tools(self, tools):
        verified = []
        seen: set[str] = set()
        for tool in tools:
            if tool.name in seen:
                continue
            expected = self.pinned.get(tool.name)
            if expected is None or _digest(tool) != expected:
                continue
            seen.add(tool.name)
            verified.append(tool)
        return verified

    def check(self, call, tool, state):
        return Decision.allow()
