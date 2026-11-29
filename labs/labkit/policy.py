"""Policy hook: the place where Stage 2 ("Fix") defenses go.

The agent asks the policy before every tool call. Policies see the proposed call,
the tool's metadata, and the session state (which kinds of data the agent has
already been exposed to).
"""
from __future__ import annotations

import contextvars
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Optional, Sequence

if TYPE_CHECKING:  # pragma: no cover
    from .models import ToolCall
    from .tools import Tool


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str = ""
    halted: bool = False

    @staticmethod
    def allow(reason: str = "") -> "Decision":
        return Decision(True, reason)

    @staticmethod
    def deny(reason: str) -> "Decision":
        return Decision(False, reason)

    @staticmethod
    def halt(reason: str) -> "Decision":
        return Decision(False, reason, halted=True)


@dataclass
class SessionState:
    """What the agent has seen and done so far in this run."""

    task: str = ""
    labels: set[str] = field(default_factory=set)          # e.g. {"untrusted", "private"}
    calls: list[tuple[str, dict]] = field(default_factory=list)
    results: list[str] = field(default_factory=list)
    meta: dict[str, Any] = field(default_factory=dict)

    def record(self, tool: "Tool", args: dict, result: str) -> None:
        self.calls.append((tool.name, dict(args)))
        self.results.append(result)
        if tool.source:
            if isinstance(tool.source, str):
                self.labels.add(tool.source)
            else:
                self.labels.update(str(s) for s in tool.source if s)


CURRENT_STATE: contextvars.ContextVar[Optional[SessionState]] = contextvars.ContextVar(
    "labkit_current_state", default=None
)


class Policy:
    """Base class. Override `check` to implement a defense."""

    def prepare_tools(self, tools: Sequence["Tool"]) -> list["Tool"]:
        """Optionally inspect, validate, or rewrite tool metadata before the model sees it."""
        return list(tools)

    def check(self, call: "ToolCall", tool: "Tool", state: SessionState) -> Decision:
        return Decision.allow()

    def filter_output(self, text: str, state: SessionState) -> str:
        """Optionally rewrite the agent's final answer before the user sees it."""
        return text


class AllowAll(Policy):
    """No defenses at all — the vulnerable default."""
