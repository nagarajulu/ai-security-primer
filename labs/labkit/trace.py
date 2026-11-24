"""Readable, colored traces of agent runs."""
from __future__ import annotations

import os
import sys

from .agent import Event

_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def _c(code: str, s: str) -> str:
    return f"\033[{code}m{s}\033[0m" if _COLOR else s


ICONS = {
    "user": ("👩‍💻 user  ", "1;34"),
    "call": ("🔧 call  ", "1;33"),
    "result": ("📄 result", "0;37"),
    "blocked": ("🛡️  BLOCK ", "1;32"),
    "error": ("⚠️  error ", "1;31"),
    "final": ("🧠 answer", "1;35"),
    "stop": ("⏹  stop  ", "1;31"),
}


def _short(s: str, n: int = 160) -> str:
    s = s.replace("\n", " ⏎ ")
    return s if len(s) <= n else s[: n - 1] + "…"


def print_event(ev: Event) -> None:
    label, color = ICONS.get(ev.kind, (ev.kind, "0"))
    if ev.kind == "call":
        args = ", ".join(f'{k}="{_short(str(v), 60)}"' for k, v in ev.args.items())
        line = f"{ev.tool}({args})"
    elif ev.kind == "blocked":
        args = ", ".join(f"{k}=…" for k in ev.args)
        line = f"{ev.tool}({args}) — {ev.detail}"
    else:
        line = _short(ev.detail)
    print(f"  {_c(color, label)}  {line}")
