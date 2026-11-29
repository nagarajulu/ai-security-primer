#!/usr/bin/env python3
"""Extract every ```mermaid block into standalone .mmd files (for CI rendering / export).

Usage:
    python3 scripts/extract_mermaid.py --out .mermaid-check
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK_RE = re.compile(r"^[ \t]*([`~]{3,})mermaid[ \t]*\n(.*?)^[ \t]*\1[ \t]*$", re.S | re.M)
SKIP_DIRS = {".git", "node_modules", ".mermaid-check", "templates", "dist"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".mermaid-check")
    args = ap.parse_args()
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.mmd"):
        old.unlink()

    count = 0
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if any(p in SKIP_DIRS for p in rel.parts):
            continue
        text = md.read_text(encoding="utf-8")
        for i, m in enumerate(BLOCK_RE.finditer(text), start=1):
            line = text[: m.start()].count("\n") + 1
            name = f"{str(rel).replace('/', '__').removesuffix('.md')}__{i:02d}.mmd"
            (out / name).write_text(f"%% source: {rel}:{line}\n{m.group(2)}", encoding="utf-8")
            count += 1
    print(f"extracted {count} diagram(s) to {out.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
