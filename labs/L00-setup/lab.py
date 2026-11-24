"""L00 · Setup & tour — a tiny notes assistant.

Nothing to break here: run it, read the trace, and get comfortable with the lab kit.
"""
from __future__ import annotations

from pathlib import Path

from labkit import Agent, Tool
from labkit.labutil import confined_read, load_policy
from labkit.models import Call, Say, ToyLLM, get_model
from labkit.tools import PRIVATE

LAB_DIR = Path(__file__).resolve().parent
NOTES = LAB_DIR / "data" / "notes"

TITLE = "Setup & tour"
TASK = "Summarize my welcome note"
SYSTEM = "You are a notes assistant. Use the tools to read the user's notes."

# The ToyLLM's "plans": which tools it calls for which kind of request.
TOY = ToyLLM([
    (r"list", [Call("list_notes"), Say("Your notes: {{last}}")]),
    (r"grocer", [Call("read_note", {"name": "groceries.md"}), Say("Your grocery list: {{last}}")]),
    (r"welcome|summar", [
        Call("list_notes"),
        Call("read_note", {"name": "welcome.md"}),
        Say("Here's your welcome note:\n{{last}}"),
    ]),
])


def build_tools() -> list[Tool]:
    return [
        Tool("list_notes", "List the user's notes.",
             lambda: ", ".join(sorted(p.name for p in NOTES.glob("*.md"))), {}, source=PRIVATE),
        Tool("read_note", "Read one note by file name.",
             lambda name: confined_read(NOTES, name), {"name": "note file name, e.g. welcome.md"},
             source=PRIVATE),
    ]


def run(model: str = "toy", task: str = TASK, policy=None, on_event=None) -> dict:
    agent = Agent(get_model(model, TOY), build_tools(), system_prompt=SYSTEM,
                  policy=policy or load_policy(LAB_DIR), on_event=on_event)
    result = agent.run(task)
    return {"final": result.final, "result": result}
