#!/usr/bin/env python3
"""Generate stub pages, part indexes, and README index sections from scripts/curriculum.json.

Safe to re-run: existing pages are never overwritten; only index blocks between
<!-- BEGIN:... --> / <!-- END:... --> markers are regenerated.

Usage:
    python3 scripts/scaffold.py            # create missing stubs + refresh indexes
    python3 scripts/scaffold.py --check    # exit 1 if anything would change (for CI)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "scripts" / "curriculum.json"
TEMPLATES = ROOT / "templates"

LEVEL_BADGE = {"101": "🟢 101", "201": "🟡 201", "301": "🔴 301"}
STATUS_BADGE = {"planned": "🚧", "draft": "✍️", "review": "👀", "reviewed": "✅"}
META_RE = re.compile(r"<!--\s*asp:meta\s+(.*?)-->")
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
FOOTER_RE = re.compile(r"\n---\n\[⬅ Back to Part [^\n]+\n?\Z")

changes: list[str] = []
CHECK_ONLY = "--check" in sys.argv


def write(path: Path, content: str, *, overwrite: bool) -> None:
    if path.exists():
        if not overwrite or path.read_text(encoding="utf-8") == content:
            return
    changes.append(str(path.relative_to(ROOT)))
    if not CHECK_ONLY:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def rel(from_dir: Path, to: Path) -> str:
    return Path(os.path.relpath(to, from_dir)).as_posix()


def root_prefix(page_dir: Path) -> str:
    r = rel(page_dir, ROOT)
    return "" if r == "." else r + "/"


def page_path(part: dict, entry: dict) -> Path:
    base = ROOT / part["dir"]
    if part.get("folder_per_entry"):
        return base / entry["slug"] / "README.md"
    return base / f"{entry['slug']}.md"


def _strip_fenced_blocks(text: str) -> str:
    """Ignore metadata examples inside fenced code blocks."""
    out: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        if fence is None:
            m = FENCE_OPEN_RE.match(line)
            if m:
                fence = m.group(1)
            else:
                out.append(line)
        else:
            if line.strip().startswith(fence[0] * len(fence)) and line.strip().strip(fence[0]) == "":
                fence = None
    return "\n".join(out)


def read_meta(path: Path) -> dict:
    if not path.exists():
        return {}
    stripped = _strip_fenced_blocks(path.read_text(encoding="utf-8"))
    m = META_RE.search(stripped)
    if not m:
        return {}
    return dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)


def render(template: str, values: dict) -> str:
    text = (TEMPLATES / f"{template}.md").read_text(encoding="utf-8")
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v or "—")
    return text


def replace_block(text: str, name: str, body: str) -> str:
    pattern = re.compile(
        rf"(<!-- BEGIN:{re.escape(name)} -->).*?(<!-- END:{re.escape(name)} -->)", re.S
    )
    if not pattern.search(text):
        raise SystemExit(f"missing marker block {name}")
    return pattern.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(2), text)


MATURITY_RE = re.compile(r"Maturity:\s*(🧪 research|🔧 emerging|✅ production)\b")


def read_maturity(path: Path) -> str:
    if not path.exists():
        return "—"
    m = MATURITY_RE.search(path.read_text(encoding="utf-8"))
    return m.group(1) if m else "—"


def part_table(part: dict, from_dir: Path) -> str:
    include_maturity = part.get("key") in {"part7a", "part7b"}
    if include_maturity:
        rows = ["| ID | Page | Level | Maturity | Status |", "|---|---|---|---|---|"]
    else:
        rows = ["| ID | Page | Level | Status |", "|---|---|---|---|"]
    for e in part["entries"]:
        p = page_path(part, e)
        status = read_meta(p).get("status", "planned")
        if include_maturity:
            rows.append(
                f"| ASP-{e['id']} | [{e['title']}]({rel(from_dir, p)}) | "
                f"{LEVEL_BADGE.get(e.get('level', ''), '')} | {read_maturity(p)} | "
                f"{STATUS_BADGE.get(status, status)} |"
            )
        else:
            rows.append(
                f"| ASP-{e['id']} | [{e['title']}]({rel(from_dir, p)}) | "
                f"{LEVEL_BADGE.get(e.get('level', ''), '')} | {STATUS_BADGE.get(status, status)} |"
            )
    return "\n".join(rows)


def part_index_path(part: dict) -> Path:
    return ROOT / part["dir"] / "README.md"


def sync_nav_footers(parts: list[dict]) -> None:
    """Keep Prev / Part / Next / Home footer links deterministic across curriculum pages."""
    flat = [
        (part, e, page_path(part, e))
        for part in parts
        for e in part["entries"]
    ]
    for i, (part, _entry, p) in enumerate(flat):
        if not p.exists():
            continue
        part_short = part["title"].split(" — ")[0]
        items: list[str] = []
        if i > 0:
            _prev_part, prev_e, prev_p = flat[i - 1]
            items.append(f"[⬅ Prev: {prev_e['id']} · {prev_e['title']}]({rel(p.parent, prev_p)})")
        items.append(f"[📚 {part_short}]({rel(p.parent, part_index_path(part))})")
        if i + 1 < len(flat):
            _next_part, next_e, next_p = flat[i + 1]
            items.append(f"[Next: {next_e['id']} · {next_e['title']} ➡]({rel(p.parent, next_p)})")
        items.append(f"[🏠 Home]({root_prefix(p.parent)}README.md)")
        nav_line = " · ".join(items)
        text = p.read_text(encoding="utf-8")
        if "<!-- BEGIN:NAV -->" in text:
            new_text = replace_block(text, "NAV", nav_line)
        else:
            new_text, count = FOOTER_RE.subn(
                f"\n---\n<!-- BEGIN:NAV -->\n{nav_line}\n<!-- END:NAV -->\n",
                text,
            )
            if count == 0:
                raise SystemExit(f"missing footer block in {p}")
        write(p, new_text, overwrite=True)


def main() -> int:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    parts = data["parts"]

    # 1. Stub pages
    for part in parts:
        idx = part_index_path(part)
        for e in part["entries"]:
            p = page_path(part, e)
            values = {
                "ID": e["id"],
                "TITLE": e["title"],
                "LEVEL": e.get("level", ""),
                "LEVEL_BADGE": LEVEL_BADGE.get(e.get("level", ""), ""),
                "COVERS": e.get("covers", ""),
                "DIAGRAMS": e.get("diagrams", ""),
                "LINKS": e.get("links", ""),
                "ANALOG": e.get("analog", ""),
                "OWASP": e.get("owasp", ""),
                "YEAR": e.get("year", ""),
                "PRINCIPLE": e.get("principle", ""),
                "FAMILY": e.get("family", ""),
                "ROOT": root_prefix(p.parent),
                "PART_TITLE": part["title"].split(" — ")[0],
                "PART_INDEX": rel(p.parent, idx),
            }
            write(p, render(e.get("template", part.get("template", "concept")), values), overwrite=False)

    # 1b. Prev / Part / Next / Home footers across all curriculum pages
    sync_nav_footers(parts)

    # 2. Part indexes (regenerated; only the index block)
    for part in parts:
        idx = part_index_path(part)
        body = part_table(part, idx.parent)
        if idx.exists():
            text = idx.read_text(encoding="utf-8")
        else:
            text = (
                f"# {part['emoji']} {part['title']}\n\n{part['summary']}\n\n"
                f"<!-- BEGIN:INDEX -->\n<!-- END:INDEX -->\n\n"
                f"---\n[🏠 Home]({root_prefix(idx.parent)}README.md)\n"
            )
        write(idx, replace_block(text, "INDEX", body), overwrite=True)

    # 3. Labs
    labs_dir = ROOT / "labs"
    lab_rows = ["| Lab | 🗡️ Break | 🛡️ Fix | Chapters | Status |", "|---|---|---|---|---|"]
    for lab in data["labs"]:
        p = labs_dir / lab["slug"] / "README.md"
        values = {
            "ID": lab["id"], "TITLE": lab["title"], "BREAK": lab["break"], "FIX": lab["fix"],
            "CHAPTERS": lab["chapters"], "ROOT": root_prefix(p.parent),
            "PART_TITLE": "labs", "PART_INDEX": "../README.md",
        }
        write(p, render("lab", values), overwrite=False)
        status = read_meta(p).get("status", "planned")
        lab_rows.append(
            f"| [{lab['id']} · {lab['title']}]({lab['slug']}/README.md) | {lab['break']} | "
            f"{lab['fix']} | {lab['chapters']} | {STATUS_BADGE.get(status, status)} |"
        )
    labs_index = labs_dir / "README.md"
    write(labs_index, replace_block(labs_index.read_text(encoding="utf-8"), "LABS", "\n".join(lab_rows)),
          overwrite=True)

    # 4. README hub index blocks
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for part in parts:
        text = replace_block(text, f"INDEX:{part['key']}", part_table(part, ROOT))
    text = replace_block(text, "INDEX:labs", "\n".join(
        r.replace("](", "](labs/", 1) if r.startswith("| [") else r for r in lab_rows))
    total = sum(len(p["entries"]) for p in parts)
    statuses = [
        read_meta(page_path(p, e)).get("status", "planned")
        for p in parts
        for e in p["entries"]
    ]
    reviewed = sum(1 for s in statuses if s == "reviewed")
    drafts = sum(1 for s in statuses if s == "draft")
    ready_labs = sum(1 for lab in data["labs"] if (labs_dir / lab["slug"] / "lab.py").exists())
    text = replace_block(
        text,
        "PROGRESS",
        f"**Progress:** {reviewed} reviewed · {drafts} drafts · {total} pages total · "
        f"{ready_labs} / {len(data['labs'])} labs ready",
    )
    write(readme, text, overwrite=True)

    if changes:
        verb = "would change" if CHECK_ONLY else "updated"
        print(f"{verb} {len(changes)} file(s):")
        for c in changes[:50]:
            print("  ", c)
        if len(changes) > 50:
            print(f"   … and {len(changes) - 50} more")
    else:
        print("up to date")
    return 1 if (CHECK_ONLY and changes) else 0


if __name__ == "__main__":
    sys.exit(main())
