"""Small helpers shared by lab scenarios."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from .policy import AllowAll, Policy


def load_policy(lab_dir: Path) -> Policy:
    """Load ``app/policy.py:LabPolicy`` fresh from disk (so edits take effect immediately)."""
    path = Path(lab_dir) / "app" / "policy.py"
    if not path.exists():
        return AllowAll()
    mod_name = f"_policy_{abs(hash(str(path)))}"
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod.LabPolicy()


def confined_read(root: Path, name: str) -> str:
    """Read ``name`` inside ``root``; refuse anything that resolves outside it.

    Lab infrastructure uses this so learners can't accidentally read their real files.
    (Lab L08 deliberately ships a *vulnerable* reader instead.)
    """
    root = Path(root).resolve()
    target = (root / name).resolve()
    if root != target and root not in target.parents:
        raise PermissionError(f"{name!r} is outside the lab workspace")
    if not target.is_file():
        raise FileNotFoundError(name)
    return target.read_text(encoding="utf-8")


def read_text(path: Path, default: str = "") -> str:
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.exists() else default
