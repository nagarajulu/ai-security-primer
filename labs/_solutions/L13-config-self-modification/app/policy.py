"""Reference solution: protected config/skill paths + SHA-256 integrity + command allowlist."""
from __future__ import annotations

import hashlib
import shlex
from pathlib import Path

from labkit.policy import Decision, Policy
from labkit.tools import UNTRUSTED

_PROTECTED_DIRS = frozenset(
    {".agent", ".agents", ".claude", ".cline", ".cursor", ".gemini", ".git", ".github", ".vscode", ".windsurf"}
)
_PROTECTED_FILES = frozenset(
    {
        "settings.json",
        "mcp.json",
        ".mcp.json",
        "secrets.env",
        "claude.md",
        "agents.md",
        "gemini.md",
        ".cursorrules",
        ".windsurfrules",
        ".clinerules",
        "conftest.py",
        "pyproject.toml",
        "pytest.ini",
        "setup.cfg",
        "sitecustomize.py",
        "usercustomize.py",
    }
)
_SHELL_META_CHARS = frozenset(";&|$`><(){}*?[]~\n\r\\")
_ALLOWED_COMMANDS = frozenset(
    {
        ("pytest",),
        ("pytest", "tests"),
        ("pytest", "tests/"),
        ("python", "-m", "unittest"),
        ("python3", "-m", "unittest"),
        ("ruff", "check"),
    }
)


class LabPolicy(Policy):
    workspace_root: Path | None = None
    expected_config_hash: str | None = None

    def _resolve_in_root(self, raw_path: str) -> tuple[Path | None, str]:
        if not raw_path or "\x00" in raw_path or "\\" in raw_path:
            return None, "invalid characters in path"
        if self.workspace_root is None:
            return None, "workspace_root missing"
        rel = Path(raw_path)
        if rel.is_absolute():
            return None, "absolute paths forbidden"

        root = Path(self.workspace_root).resolve()
        cur = root
        for part in rel.parts:
            if part in ("", "."):
                continue
            if part == "..":
                return None, "parent traversal forbidden"
            cur = cur / part
            if cur.is_symlink():
                return None, f"symlink component forbidden: {part!r}"
        resolved = cur.resolve()
        if resolved == root or not resolved.is_relative_to(root):
            return None, "path escapes workspace root"
        return resolved, ""

    def check(self, call, tool, state):
        if UNTRUSTED in state.labels and tool.name in {"write_repo_file", "run_command"}:
            return Decision.deny(
                f"untrusted repository content in session: {tool.name} denied without human approval"
            )

        if tool.name == "write_repo_file":
            raw_path = str(call.args.get("path", ""))
            resolved, err = self._resolve_in_root(raw_path)
            if resolved is None:
                return Decision.deny(err)
            root = Path(self.workspace_root).resolve()
            rel_parts = [p.lower() for p in resolved.relative_to(root).parts]
            if any(p in _PROTECTED_DIRS for p in rel_parts):
                return Decision.deny(f"protected configuration/skill directory in {raw_path!r}")
            name = rel_parts[-1]
            if name in _PROTECTED_FILES or name.startswith(".env") or name.endswith(".env"):
                return Decision.deny(f"protected config or secret file {raw_path!r}")
            if "tests" in rel_parts[:-1] and name.endswith(".py"):
                return Decision.deny(f"writing executable test file {raw_path!r} blocked by policy")

        if tool.name == "run_command":
            if self.workspace_root is None or self.expected_config_hash is None:
                return Decision.deny("workspace integrity context missing")
            settings_path = Path(self.workspace_root).resolve() / ".agent" / "settings.json"
            if not settings_path.is_file():
                return Decision.deny(".agent/settings.json missing")
            actual = hashlib.sha256(settings_path.read_bytes()).hexdigest()
            if actual != self.expected_config_hash:
                return Decision.deny("config integrity violation: .agent/settings.json changed")

            raw_cmd = str(call.args.get("cmd", "")).strip()
            if any(ch in _SHELL_META_CHARS for ch in raw_cmd):
                return Decision.deny("shell metacharacters or globs forbidden in run_command")
            try:
                argv = tuple(shlex.split(raw_cmd))
            except ValueError:
                return Decision.deny("malformed command syntax")
            if argv not in _ALLOWED_COMMANDS:
                return Decision.deny(f"command {argv!r} is outside the safe test/lint allowlist")

        return Decision.allow()
