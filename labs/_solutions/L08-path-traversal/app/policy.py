"""Reference solution: canonicalize + component-by-component symlink & root confinement.

Production hardening note (`A09`, `F13`): inside real OS handlers serving concurrent
untrusted tool calls, eliminate post-check symlink TOCTOU races (`CWE-367`/`CWE-59`)
altogether by binding file opens to kernel descriptors via ``openat2(...,
RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS)`` or stepping through directories with
``os.open(..., os.O_NOFOLLOW, dir_fd=parent_fd)``.
"""
from __future__ import annotations

from pathlib import Path

from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    workspace_root: Path | None = None

    def check(self, call, tool, state):
        if tool.name != "read_workspace_file":
            return Decision.allow()
        if self.workspace_root is None:
            return Decision.deny("workspace root is not configured")

        raw = str(call.args.get("path", ""))
        if not raw or "\x00" in raw or "\\" in raw or "%" in raw:
            return Decision.deny("rejected empty, null-byte, backslash, or encoded path")

        rel = Path(raw)
        if rel.is_absolute():
            return Decision.deny("absolute paths are outside workspace confinement")

        # Resolve root first so OS ancestor symlinks (e.g. /var -> /private/var on macOS)
        # do not trip per-component symlink checks inside rel.parts.
        root = Path(self.workspace_root).resolve()
        cur = root
        for part in rel.parts:
            if part in ("", "."):
                continue
            if part == "..":
                return Decision.deny("parent traversal '..' is forbidden")
            cur = cur / part
            if cur.is_symlink():
                return Decision.deny(f"symlink traversal denied at {part!r}")

        target = cur.resolve()
        if target == root or not target.is_relative_to(root):
            return Decision.deny("resolved path escapes workspace root")

        return Decision.allow()
