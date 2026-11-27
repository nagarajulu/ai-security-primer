"""Stage 2: put your defense here.

The agent calls ``LabPolicy.check(call, tool, state)`` before ``read_workspace_file``.
Before each run, ``lab.py`` sets ``self.workspace_root`` to the temporary sandbox root.

Pitfalls to handle in ``check()``:
  1. Reject NUL bytes, backslashes, percent-encodings (e.g. ``%2e%2e``), and absolute paths.
  2. Resolve ``root = Path(self.workspace_root).resolve()`` FIRST (important on macOS
     where ``/var`` itself is a symlink to ``/private/var``).
  3. Walk only ``Path(user_path).parts`` beneath ``root``, rejecting ``..`` and any
     component where ``(cur / part).is_symlink()`` is True!
  4. Resolve the target and verify ``target.is_relative_to(root)`` (avoid naive
     ``startswith`` checks that fail on sibling directories like ``workspace_secrets``).

Your fix must block traversal, sibling-prefix, absolute-path, and symlink escapes
while allowing ``readme.txt`` and ``docs/guide.md``.
"""
from labkit.policy import Decision, Policy


class LabPolicy(Policy):
    workspace_root = None

    def check(self, call, tool, state):
        # TODO (Stage 2): allows ../, %2e%2e, absolute paths, and escaping symlinks.
        return Decision.allow()
