"""labkit: a tiny, dependency-free toolkit for Break-and-Fix AI security labs.

Everything here uses only the Python standard library and runs on 127.0.0.1.
"""

from .agent import Agent, RunResult
from .models import ModelResponse, ToolCall, ToyLLM, get_model
from .policy import AllowAll, Decision, Policy, SessionState
from .tools import Tool

__all__ = [
    "Agent",
    "AllowAll",
    "Decision",
    "ModelResponse",
    "Policy",
    "RunResult",
    "SessionState",
    "Tool",
    "ToolCall",
    "ToyLLM",
    "get_model",
]

__version__ = "0.1.0"
