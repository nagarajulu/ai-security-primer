"""Tool definitions for lab agents."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Optional, Union

# Source labels describe what kind of data a tool *returns*.
TRUSTED = "trusted"      # e.g., the user's own settings
UNTRUSTED = "untrusted"  # anything an outsider can write: web pages, inbound email, issues
PRIVATE = "private"      # confidential data: secrets, personal files, internal records

ToolSource = Union[str, Iterable[str], None]


@dataclass
class Tool:
    """A tool the agent can call.

    Attributes:
        name: Tool name the model uses.
        description: Shown to the model.
        func: Python callable implementing the tool. Receives keyword arguments.
        params: Mapping of parameter name -> description. All parameters are strings.
        source: What kind of data the tool returns (TRUSTED / UNTRUSTED / PRIVATE / set[str] / None).
        sink: True if the tool sends data outside the system (email, HTTP, chat post...).
        raw_schema: Optional full JSON Schema preserved from an MCP server.
        annotations: Optional MCP tool annotations preserved from ``tools/list``.
        output_schema: Optional MCP ``outputSchema`` preserved from ``tools/list``.
        title: Optional human-readable MCP tool title.
    """

    name: str
    description: str
    func: Callable[..., Any]
    params: dict[str, str] = field(default_factory=dict)
    source: ToolSource = None
    sink: bool = False
    cost: float = 0.0
    raw_schema: Optional[dict[str, Any]] = None
    annotations: Optional[dict[str, Any]] = None
    output_schema: Optional[dict[str, Any]] = None
    title: Optional[str] = None

    def __call__(self, **kwargs: Any) -> str:
        unknown = set(kwargs) - set(self.params)
        if unknown:
            raise TypeError(f"unexpected argument(s) for {self.name}: {sorted(unknown)}")
        result = self.func(**kwargs)
        return result if isinstance(result, str) else str(result)

    def json_schema(self) -> dict:
        if self.raw_schema is not None:
            return dict(self.raw_schema)
        return {
            "type": "object",
            "properties": {p: {"type": "string", "description": d} for p, d in self.params.items()},
            "required": list(self.params),
        }
