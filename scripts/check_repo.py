#!/usr/bin/env python3
"""Repository consistency checks (stdlib only).

Checks:
  1. Every curriculum entry has a page whose metadata id matches.
  2. Page metadata is well formed (status values, last_reviewed format).
  3. Page IDs are unique.
  4. Every relative Markdown link points to a file that exists.
  5. Staleness: reviewed pages older than --max-age-months are reported.

Usage:
    python3 scripts/check_repo.py
    python3 scripts/check_repo.py --staleness-only --max-age-months 6
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
META_RE = re.compile(r"<!--\s*asp:meta\s+(.*?)-->")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)")
CODE_FENCE_RE = re.compile(r"```.*?```", re.S)
STATUSES = {"planned", "draft", "review", "reviewed"}
SKIP_DIRS = {".git", "node_modules", ".mermaid-check", "templates", "dist"}


def md_files() -> list[Path]:
    return [
        p for p in ROOT.rglob("*.md")
        if not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts)
    ]


def meta_of(text: str) -> dict:
    m = META_RE.search(text)
    if not m:
        return {}
    return dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)


def check_manifest(errors: list[str]) -> None:
    data = json.loads((ROOT / "scripts" / "curriculum.json").read_text(encoding="utf-8"))
    for part in data["parts"]:
        for e in part["entries"]:
            base = ROOT / part["dir"]
            path = base / e["slug"] / "README.md" if part.get("folder_per_entry") else base / f"{e['slug']}.md"
            if not path.exists():
                errors.append(f"missing page for {e['id']}: {path.relative_to(ROOT)}")
                continue
            meta = meta_of(path.read_text(encoding="utf-8"))
            if meta.get("id") != e["id"]:
                errors.append(f"{path.relative_to(ROOT)}: meta id {meta.get('id')!r} != manifest id {e['id']!r}")
    for lab in data["labs"]:
        path = ROOT / "labs" / lab["slug"] / "README.md"
        if not path.exists():
            errors.append(f"missing lab README for {lab['id']}: {path.relative_to(ROOT)}")


def check_pages(errors: list[str], stale: list[str], max_age_months: int) -> None:
    seen: dict[str, Path] = {}
    today = dt.date.today()
    for path in md_files():
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        meta = meta_of(CODE_FENCE_RE.sub("", text))
        if meta:
            pid = meta.get("id")
            if pid:
                if pid in seen and "labs" not in rel.parts:
                    errors.append(f"duplicate id {pid}: {rel} and {seen[pid]}")
                seen.setdefault(pid, rel)
            status = meta.get("status")
            if status not in STATUSES:
                errors.append(f"{rel}: invalid status {status!r}")
            lr = meta.get("last_reviewed", "never")
            if status == "reviewed":
                if not re.fullmatch(r"\d{4}-\d{2}", lr):
                    errors.append(f"{rel}: reviewed pages need last_reviewed=YYYY-MM (got {lr!r})")
                else:
                    y, m = map(int, lr.split("-"))
                    age = (today.year - y) * 12 + (today.month - m)
                    if age > max_age_months:
                        stale.append(f"{rel}: last reviewed {lr} ({age} months ago)")

        # Relative links (ignore code blocks)
        body = CODE_FENCE_RE.sub("", text)
        for m in LINK_RE.finditer(body):
            target = m.group(1) or m.group(2)
            if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            target_path = unquote(target.split("#", 1)[0])
            if "{{" in target_path:
                continue
            resolved = (path.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"{rel}: broken link -> {target}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--staleness-only", action="store_true")
    ap.add_argument("--max-age-months", type=int, default=6)
    args = ap.parse_args()

    errors: list[str] = []
    stale: list[str] = []
    if not args.staleness_only:
        check_manifest(errors)
    check_pages(errors if not args.staleness_only else [], stale, args.max_age_months)

    for s in stale:
        print(f"STALE  {s}")
    for e in errors:
        print(f"ERROR  {e}")
    if errors:
        print(f"\n{len(errors)} error(s)")
        return 1
    print(f"ok ({len(md_files())} markdown files checked, {len(stale)} stale)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
