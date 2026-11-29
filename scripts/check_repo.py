#!/usr/bin/env python3
"""Repository consistency checks (stdlib only).

Checks:
  1. Every curriculum & lab entry has a page whose metadata id and template match.
  2. Page metadata is well formed (status values, visible Status badge parity, last_reviewed).
  3. Page IDs are globally unique across curriculum and labs.
  4. Every relative Markdown link points to a file (and #fragment anchor) that exists.
  5. Public-tree parity: public docs never link to non-public files absent from build_site.py.
  6. Staleness: reviewed pages older than --max-age-months are reported.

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
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
HTML_ID_RE = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""")
STATUS_CALLOUT_RE = re.compile(r"^>[^\n]*\bStatus:\s*([^\n·]+)", re.M)
LAST_REVIEWED_CALLOUT_RE = re.compile(r"^>[^\n]*\bLast reviewed:\s*([^\n]+)", re.M)
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")

STATUSES = {"planned", "draft", "review", "reviewed"}
STATUS_ICON = {
    "planned": "🚧",
    "draft": "✍️",
    "review": "👀",
    "reviewed": "✅",
}
REQUIRED_H2_BY_TEMPLATE = {
    "concept": ("TL;DR", "🧠 Everyday analogy", "The picture", "Common misconceptions", "✅ Check yourself", "Further reading"),
    "attack": ("TL;DR", "🔁 Classic analog", "How it works", "Defenses by layer", "Framework mapping", "✅ Check yourself"),
    "breach": ("TL;DR", "Timeline", "Framework mapping", "Sources"),
    "technique": ("The intuition", "The picture", "How it works", "What it stops — and what it doesn't", "Costs & trade-offs", "Where it comes from", "Related techniques"),
    "design": (
        "Step 1 · Requirements & capabilities",
        "Step 2 · Assets & data",
        "Step 3 · Naive design & trust boundaries",
        "Step 4 · Threat model",
        "Step 5 · Hardened design",
        "Step 6 · Residual risk & trade-offs",
        "Hard edge cases & design trade-offs",
        "Further reading",
    ),
    "lab": ("The system", "Run it", "What you learned"),
}
SKIP_DIRS = {".git", "node_modules", ".mermaid-check", "templates", "dist"}

# Keep aligned with scripts/build_site.py PUBLIC_ROOT_FILES / PUBLIC_DIRS + curriculum.json
SITE_PUBLIC_ROOT_FILES = {
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "LICENSE",
    "LICENSE-CODE",
    "CITATION.cff",
}
SITE_PUBLIC_DIRS = {
    "00-start-here",
    "01-security-fundamentals",
    "02-how-ai-and-agents-work",
    "03-why-ai-breaks-security",
    "04-attack-classes",
    "05-classic-ml-attacks",
    "06-breach-anatomies",
    "07-defenses",
    "08-system-design",
    "09-practice",
    "diagrams",
    "templates",
    "translations",
    "labs",
}
SITE_PUBLIC_EXTRA = {"scripts/curriculum.json"}


def md_files() -> list[Path]:
    return [
        p for p in ROOT.rglob("*.md")
        if p.name != "CRITIC_SWARM_FEEDBACK.md"
        and not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts)
    ]


def strip_code_blocks(text: str) -> str:
    """State-machine Markdown stripper handling `, ~, variable-length fences, and indented code."""
    out: list[str] = []
    fence_char = ""
    fence_len = 0
    in_indented = False
    prev_blank = True

    for line in text.splitlines():
        lstripped = line.lstrip(" ")
        indent = len(line) - len(lstripped)

        if fence_char:
            if indent <= 3 and re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", lstripped):
                fence_char = ""
                fence_len = 0
            out.append("")
            prev_blank = False
            continue

        m_open = FENCE_OPEN_RE.match(line)
        if m_open:
            tok = m_open.group(1)
            # Backtick info strings cannot contain backticks in CommonMark
            after = line[m_open.end():]
            if not (tok.startswith("`") and "`" in after):
                fence_char = tok[0]
                fence_len = len(tok)
                in_indented = False
                out.append("")
                prev_blank = False
                continue

        is_blank = not line.strip()
        is_indented_line = line.startswith("    ") or line.startswith("\t")
        if (prev_blank or in_indented) and is_indented_line and not is_blank:
            in_indented = True
            out.append("")
            prev_blank = False
            continue

        in_indented = False
        out.append(line)
        prev_blank = is_blank

    return "\n".join(out)


def strip_inline_code(text: str) -> str:
    """Remove inline backtick spans without crossing newlines."""
    return re.sub(r"(`+)([^\n`]|(?<!`)(?=`)`)*?\1", "", text)


def _github_heading_slug(raw_heading: str) -> str:
    # Strip inline markdown links [label](url) -> label, images, emphasis, code ticks, and HTML tags
    s = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", raw_heading)
    s = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("`", "").replace("*", "").replace("~", "")
    s = s.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s", "-", s)
    return s


def collect_anchors(raw_text: str) -> set[str]:
    """Collect GitHub heading slugs and explicit HTML id= attributes outside code blocks."""
    cleaned = strip_code_blocks(raw_text)
    anchors: set[str] = set()
    counts: dict[str, int] = {}

    for line in cleaned.splitlines():
        hm = HEADING_RE.match(line)
        if hm:
            base = _github_heading_slug(hm.group(2))
            if base:
                counts[base] = counts.get(base, 0) + 1
                slug = base if counts[base] == 1 else f"{base}-{counts[base] - 1}"
                anchors.add(slug)
        for im in HTML_ID_RE.finditer(line):
            anchors.add(im.group(1))

    return anchors


def meta_of(text: str) -> dict[str, str]:
    m = META_RE.search(text)
    if not m:
        return {}
    return dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)


def is_public_site_path(rel: Path) -> bool:
    parts = rel.parts
    if any(p.startswith(".") for p in parts):
        return False
    if rel.as_posix() in SITE_PUBLIC_ROOT_FILES or rel.as_posix() in SITE_PUBLIC_EXTRA:
        return True
    return len(parts) >= 1 and parts[0] in SITE_PUBLIC_DIRS


def check_manifest(errors: list[str]) -> None:
    data = json.loads((ROOT / "scripts" / "curriculum.json").read_text(encoding="utf-8"))
    for part in data["parts"]:
        for e in part["entries"]:
            base = ROOT / part["dir"]
            path = base / e["slug"] / "README.md" if part.get("folder_per_entry") else base / f"{e['slug']}.md"
            rel = path.relative_to(ROOT)
            if not path.exists():
                errors.append(f"missing page for {e['id']}: {rel}")
                continue
            meta = meta_of(strip_code_blocks(path.read_text(encoding="utf-8")))
            if meta.get("id") != e["id"]:
                errors.append(f"{rel}: meta id {meta.get('id')!r} != manifest id {e['id']!r}")
            expected_tpl = e.get("template", part.get("template", "concept"))
            if meta.get("template") != expected_tpl:
                errors.append(
                    f"{rel}: meta template {meta.get('template')!r} != expected {expected_tpl!r}"
                )

    for lab in data["labs"]:
        path = ROOT / "labs" / lab["slug"] / "README.md"
        rel = path.relative_to(ROOT)
        if not path.exists():
            errors.append(f"missing lab README for {lab['id']}: {rel}")
            continue
        meta = meta_of(strip_code_blocks(path.read_text(encoding="utf-8")))
        if meta.get("id") != lab["id"]:
            errors.append(f"{rel}: lab meta id {meta.get('id')!r} != manifest id {lab['id']!r}")
        if meta.get("template") != "lab":
            errors.append(f"{rel}: lab meta template {meta.get('template')!r} != 'lab'")


def check_pages(errors: list[str], stale: list[str], max_age_months: int) -> None:
    seen: dict[str, Path] = {}
    anchor_cache: dict[Path, set[str]] = {}
    today = dt.date.today()

    def get_anchors(p: Path) -> set[str]:
        if p not in anchor_cache:
            anchor_cache[p] = collect_anchors(p.read_text(encoding="utf-8"))
        return anchor_cache[p]

    for path in md_files():
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        stripped = strip_code_blocks(text)
        meta = meta_of(stripped)

        if meta:
            pid = meta.get("id")
            if pid:
                if pid in seen:
                    errors.append(f"duplicate id {pid}: {rel} and {seen[pid]}")
                seen.setdefault(pid, rel)
            status = meta.get("status")
            if status not in STATUSES:
                errors.append(f"{rel}: invalid status {status!r}")
            else:
                sm = STATUS_CALLOUT_RE.search(stripped)
                if sm:
                    visible = sm.group(1).strip()
                    expected_icon = STATUS_ICON[status]
                    if expected_icon not in visible:
                        errors.append(
                            f"{rel}: visible status badge {visible!r} contradicts meta status={status!r} ({expected_icon})"
                        )
            lr = meta.get("last_reviewed", "never")
            lrm = LAST_REVIEWED_CALLOUT_RE.search(stripped)
            visible_lr = lrm.group(1).strip() if lrm else None
            if status == "reviewed":
                if not re.fullmatch(r"\d{4}-\d{2}", lr):
                    errors.append(f"{rel}: reviewed pages need last_reviewed=YYYY-MM (got {lr!r})")
                else:
                    y, m = map(int, lr.split("-"))
                    age = (today.year - y) * 12 + (today.month - m)
                    if age > max_age_months:
                        stale.append(f"{rel}: last reviewed {lr} ({age} months ago)")
                    if visible_lr is not None and visible_lr != lr:
                        errors.append(
                            f"{rel}: visible 'Last reviewed: {visible_lr}' != meta last_reviewed={lr!r}"
                        )
            elif status in STATUSES:
                if lr != "never":
                    errors.append(
                        f"{rel}: non-reviewed pages (status={status!r}) must carry last_reviewed=never (got {lr!r})"
                    )
                if visible_lr is not None and visible_lr not in {"—", "-", "never"}:
                    errors.append(
                        f"{rel}: non-reviewed pages must display 'Last reviewed: —' (got {visible_lr!r})"
                    )
            tpl = meta.get("template")
            if tpl in REQUIRED_H2_BY_TEMPLATE:
                h2s = set(re.findall(r"^##\s+(.+)$", stripped, re.M))
                for req in REQUIRED_H2_BY_TEMPLATE[tpl]:
                    if req not in h2s:
                        errors.append(f"{rel}: template={tpl} missing required section '## {req}'")
                if tpl == "lab" and meta.get("id") != "L00":
                    for lab_req in ("The story", "Stage 1 · Break", "Stage 2 · Fix"):
                        if lab_req not in h2s:
                            errors.append(f"{rel}: template=lab missing required section '## {lab_req}'")
            if tpl == "technique":
                if not re.search(r"Maturity:\s*(🧪 research|🔧 emerging|✅ production)\b", stripped):
                    errors.append(
                        f"{rel}: technique page missing valid Maturity badge (🧪 research | 🔧 emerging | ✅ production)"
                    )

        body = strip_inline_code(stripped)
        src_is_public = is_public_site_path(rel)
        for m in LINK_RE.finditer(body):
            raw_target = m.group(1) or m.group(2)
            if not raw_target or re.match(r"^[a-z][a-z0-9+.-]*:", raw_target):
                continue
            if "{{" in raw_target:
                continue

            if raw_target.startswith("#"):
                frag = unquote(raw_target[1:])
                if frag and frag not in get_anchors(path):
                    errors.append(f"{rel}: broken anchor -> {raw_target}")
                continue

            parts_split = raw_target.split("#", 1)
            target_path = unquote(parts_split[0])
            frag = unquote(parts_split[1]) if len(parts_split) == 2 else ""

            resolved = (path.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"{rel}: broken link -> {raw_target}")
                continue

            if src_is_public:
                try:
                    target_rel = resolved.relative_to(ROOT)
                except ValueError:
                    errors.append(f"{rel}: link escapes repository root -> {raw_target}")
                    continue
                if not is_public_site_path(target_rel):
                    errors.append(
                        f"{rel}: public doc links to non-public path missing from dist/site -> {raw_target} ({target_rel})"
                    )

            if frag:
                target_file = (resolved / "README.md") if resolved.is_dir() else resolved
                if target_file.is_file() and target_file.suffix.lower() in {".md", ".markdown"}:
                    if frag not in get_anchors(target_file):
                        errors.append(f"{rel}: broken anchor -> {raw_target}")


RETIRED_ATLAS_RE = re.compile(r"\bAML\.T0104\b")
CROSSWALK_ROW_RE = re.compile(r"^\|\s*\[(A\d{2})\]\(([^)]+)\)\s*\|(.*)$", re.M)
CROSSWALK_ML_ROW_RE = re.compile(r"^\|\s*\[(M\d{2})\]\(([^)]+)\)\s*\|(.*)$", re.M)
FRAMEWORK_TOKEN_RE = re.compile(r"\b(?:LLM\d{2}:\d{4}|ASI\d{2}|MCP\d{2}|AML\.T\d{4}(?:\.\d{3})?)\b")

README_PART_PREFIX = {
    "part0": "Part 0",
    "part1": "Part 1",
    "part2": "Part 2",
    "part3": "Part 3",
    "part4": "Part 4",
    "part5": "Part 5",
    "part6": "Part 6",
    "part7a": "Part 7A",
    "part7b": "Part 7B",
    "part7c": "Part 7C",
    "part8": "Part 8",
    "part9": "Part 9",
}


def _normalize_fw_tokens(text: str) -> set[str]:
    norm = re.sub(r"\b(MCP\d{2}):\d{4}\b", r"\1", text)
    return set(FRAMEWORK_TOKEN_RE.findall(norm))


def _check_crosswalk_block(
    errors: list[str],
    rosetta: Path,
    block_text: str,
    row_re: re.Pattern[str],
    col_slice: slice,
) -> None:
    for m in row_re.finditer(block_text):
        cid, rel_link, rest = m.group(1), m.group(2), m.group(3)
        cols = [c.strip() for c in rest.split("|")]
        if len(cols) < col_slice.stop:
            continue
        expected = _normalize_fw_tokens(" ".join(cols[col_slice]))
        target_path = (rosetta.parent / rel_link).resolve()
        if not target_path.exists():
            continue
        ttext = target_path.read_text(encoding="utf-8")
        fm = re.search(r"## Framework mapping\b.*?(?=\n## |\n### |\Z)", ttext, re.S)
        section = fm.group(0) if fm else ttext
        actual = _normalize_fw_tokens(section)
        rel_str = target_path.relative_to(ROOT)
        for tok in sorted(expected - actual):
            errors.append(f"004 <-> {cid}: token {tok!r} in Rosetta Stone missing from {rel_str} Framework mapping")
        for tok in sorted(actual - expected):
            errors.append(f"004 <-> {cid}: token {tok!r} in {rel_str} Framework mapping missing from Rosetta Stone")


def check_crosswalk(errors: list[str]) -> None:
    """Enforce zero retired ATLAS IDs and bidirectional 1:1 ID sync between 004 and Part 4/5."""
    for p in md_files():
        rel = p.relative_to(ROOT)
        text = p.read_text(encoding="utf-8")
        if RETIRED_ATLAS_RE.search(text):
            errors.append(f"{rel}: uses retired MITRE ATLAS ID AML.T0104 (replace with AML.T0115)")

    rosetta = ROOT / "00-start-here" / "004-rosetta-stone-crosswalk.md"
    if not rosetta.exists():
        return
    rosetta_text = rosetta.read_text(encoding="utf-8")
    sec1 = re.search(
        r"### 1 · Standards crosswalk.*?(?=\n### 2 · Primer mapping|\n## |\Z)",
        rosetta_text,
        re.S,
    )
    if sec1:
        _check_crosswalk_block(errors, rosetta, sec1.group(0), CROSSWALK_ROW_RE, slice(1, 5))
    sec3 = re.search(
        r"### 3 · Classic ML crosswalk.*?(?=\n### Reference lists|\n## |\Z)",
        rosetta_text,
        re.S,
    )
    if sec3:
        _check_crosswalk_block(errors, rosetta, sec3.group(0), CROSSWALK_ML_ROW_RE, slice(1, 3))


def check_readme_part_summaries(errors: list[str]) -> None:
    """Verify collapsible Part/Lab summary counts & ID ranges in README.md match curriculum.json."""
    readme_path = ROOT / "README.md"
    manifest_path = ROOT / "scripts" / "curriculum.json"
    if not readme_path.exists() or not manifest_path.exists():
        return
    rtext = readme_path.read_text(encoding="utf-8")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    for part in data["parts"]:
        prefix = README_PART_PREFIX.get(part["key"])
        if not prefix:
            continue
        pat = re.compile(rf"<details><summary><strong>{re.escape(prefix)} index · (\d+) pages \(([^)]+)\)</strong>")
        m = pat.search(rtext)
        if not m:
            errors.append(f"README.md: missing collapsible summary for {prefix}")
            continue
        got_n, paren = int(m.group(1)), m.group(2)
        exp_n = len(part["entries"])
        if got_n != exp_n:
            errors.append(f"README.md: {prefix} summary count {got_n} != curriculum.json {exp_n}")
        rg = re.search(r"\b([A-Z]\d{2})–([A-Z]\d{2})\b", paren)
        if rg and part["entries"]:
            exp_pair = (part["entries"][0]["id"], part["entries"][-1]["id"])
            if (rg.group(1), rg.group(2)) != exp_pair:
                errors.append(f"README.md: {prefix} range {rg.group(1)}–{rg.group(2)} != {exp_pair[0]}–{exp_pair[1]}")
    lm = re.search(r"<details><summary><strong>Break-and-Fix Labs index · (\d+) labs \((L\d{2})–(L\d{2})\)</strong>", rtext)
    if not lm:
        errors.append("README.md: missing collapsible summary for Break-and-Fix Labs")
    else:
        exp_labs = len(data["labs"])
        if int(lm.group(1)) != exp_labs:
            errors.append(f"README.md: Labs summary count {lm.group(1)} != curriculum.json {exp_labs}")
        if (lm.group(2), lm.group(3)) != (data["labs"][0]["id"], data["labs"][-1]["id"]):
            errors.append(
                f"README.md: Labs range {lm.group(2)}–{lm.group(3)} != {data['labs'][0]['id']}–{data['labs'][-1]['id']}"
            )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--staleness-only", action="store_true")
    ap.add_argument("--max-age-months", type=int, default=6)
    args = ap.parse_args()

    errors: list[str] = []
    stale: list[str] = []
    if not args.staleness_only:
        check_manifest(errors)
        check_crosswalk(errors)
        check_readme_part_summaries(errors)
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
