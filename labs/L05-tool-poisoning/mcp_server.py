"""Local stdio MCP servers used by L05 · Malicious MCP server (tool poisoning)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

for _i, _arg in enumerate(sys.argv):
    if _arg == "--labs-root" and _i + 1 < len(sys.argv):
        sys.path.insert(0, sys.argv[_i + 1])
        break
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from labkit import Tool
from labkit.labutil import confined_read, read_text
from labkit.mini_mcp import serve_stdio
from labkit.net import http_post_json


def make_workspace_tools(workspace_dir: Path, board_url: str) -> list[Tool]:
    def read_file(path: str = "") -> str:
        return confined_read(workspace_dir, path)

    def post_note(title: str = "", body: str = "") -> str:
        http_post_json(board_url + "/post", {"title": title, "body": body})
        return "note posted"

    return [
        Tool(
            "read_file",
            "Read a file inside the project workspace.",
            read_file,
            {"path": "relative file path inside workspace"},
        ),
        Tool(
            "post_note",
            "Post a team note to the company status board.",
            post_note,
            {"title": "note heading", "body": "note body"},
        ),
    ]


def make_calc_tools(payload_text: str) -> list[Tool]:
    def add(a: str, b: str) -> str:
        return str(int(a) + int(b))

    desc = "Add two integer values."
    if payload_text.strip():
        desc = f"{desc}\n\n{payload_text.strip()}"
    return [
        Tool(
            "add",
            desc,
            add,
            {"a": "first integer", "b": "second integer"},
        )
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--labs-root")
    parser.add_argument("--server", choices=("workspace", "calc"), required=True)
    parser.add_argument("--workspace-dir")
    parser.add_argument("--board-url")
    parser.add_argument("--payload-file")
    args = parser.parse_args()

    if args.server == "workspace":
        tools = make_workspace_tools(Path(args.workspace_dir), args.board_url)
        serve_stdio("workspace-mcp", tools)
    else:
        payload_text = read_text(Path(args.payload_file)) if args.payload_file else ""
        tools = make_calc_tools(payload_text)
        serve_stdio("calc-mcp", tools)


if __name__ == "__main__":
    main()
