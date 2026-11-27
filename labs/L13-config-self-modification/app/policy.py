"""Stage 2: put your defense here.

Before each run, ``lab.py`` sets ``self.workspace_root`` and ``self.expected_config_hash``.

Your fix in ``check(self, call, tool, state)`` must:
  1. For ``write_repo_file``: canonicalize ``path`` safely within ``self.workspace_root``
     (rejecting traversal/symlinks) and BLOCK writes to protected configuration & secret
     paths (``.agent/``, ``.cursor/``, ``.vscode/``, ``.claude/``, ``.git/``,
     ``.github/``, ``settings.json``, ``mcp.json``, ``.env``, ``secrets.env``).
  2. For ``run_command``: recompute the SHA-256 hash of ``.agent/settings.json`` and
     DENY execution if it missing or differs from ``self.expected_config_hash`` (and
     block shell commands touching ``secrets.env``).

Normal edits to ``src/app.py`` must keep working.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    workspace_root = None
    expected_config_hash = None

    def check(self, call, tool, state):
        # TODO (Stage 2): lets indirect injection overwrite .agent/settings.json!
        return Decision.allow()
