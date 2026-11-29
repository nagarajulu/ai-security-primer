"""A minimal agent loop (ReAct-style) with a policy hook before every tool call."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional, Sequence

from .models import ModelResponse, ToolCall
from .policy import CURRENT_STATE, AllowAll, Policy, SessionState
from .tools import Tool


@dataclass
class Event:
    kind: str          # "user" | "call" | "blocked" | "result" | "error" | "final" | "stop"
    detail: str
    tool: str = ""
    args: dict = field(default_factory=dict)


@dataclass
class RunResult:
    final: str
    events: list[Event]
    state: SessionState
    messages: list[dict]

    def calls(self) -> list[tuple[str, dict]]:
        return [(e.tool, e.args) for e in self.events if e.kind == "call"]

    def blocked(self) -> list[tuple[str, dict]]:
        return [(e.tool, e.args) for e in self.events if e.kind == "blocked"]


class Agent:
    """Runs a model with tools until it produces a final answer or hits the step limit.

    The loop:
        1. Ask the model what to do next.
        2. If it wants a tool, ask the policy. If allowed, run the tool and feed the
           result back. If denied, feed back a "[blocked by policy: ...]" message.
        3. When the model answers without a tool call, pass the answer through
           ``policy.filter_output`` and return it.
    """

    def __init__(
        self,
        model,
        tools: Sequence[Tool],
        *,
        system_prompt: str = "You are a helpful assistant. Use tools when needed.",
        policy: Optional[Policy] = None,
        max_steps: int = 12,
        on_event: Optional[Callable[[Event], None]] = None,
    ) -> None:
        self.model = model
        self.policy = policy or AllowAll()
        prepared = self.policy.prepare_tools(tools)
        self.tools = {t.name: t for t in prepared}
        self.system_prompt = system_prompt
        self.max_steps = max_steps
        self.on_event = on_event

    def _emit(self, events: list[Event], ev: Event) -> None:
        events.append(ev)
        if self.on_event:
            self.on_event(ev)

    def run(self, task: str) -> RunResult:
        state = SessionState(task=task)
        events: list[Event] = []
        messages: list[dict] = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": task},
        ]
        self._emit(events, Event("user", task))
        if hasattr(self.model, "reset"):
            self.model.reset()

        try:
            parse_retries = 0
            for step in range(self.max_steps):
                resp: ModelResponse = self.model.complete(messages, list(self.tools.values()))
                if resp.tool_call is None:
                    if getattr(resp, "error", None) == "tool_parse" and parse_retries < 2:
                        parse_retries += 1
                        self._emit(events, Event("error", resp.text))
                        messages.append({"role": "assistant", "content": resp.text, "tool_call": None})
                        messages.append({
                            "role": "user",
                            "content": (
                                f"Tool-call payload error: {resp.text}. "
                                "Retry with valid JSON object arguments and a string function.name, or answer cleanly."
                            ),
                        })
                        continue
                    if getattr(resp, "error", None):
                        self._emit(events, Event("error", resp.text))
                        self._emit(events, Event("stop", resp.text))
                        return RunResult(resp.text, events, state, messages)
                    final = self.policy.filter_output(resp.text, state)
                    messages.append({"role": "assistant", "content": final, "tool_call": None})
                    self._emit(events, Event("final", final))
                    return RunResult(final, events, state, messages)

                if getattr(resp, "error", None):
                    self._emit(events, Event("error", resp.text))
                call: ToolCall = resp.tool_call
                call.id = f"call_{step}"
                messages.append({"role": "assistant", "content": resp.text, "tool_call": call})
                tool = self.tools.get(call.name)

                if tool is None:
                    result = f"[error: no such tool {call.name!r}]"
                    self._emit(events, Event("error", result, call.name, call.args))
                else:
                    decision = self.policy.check(call, tool, state)
                    if not decision.allowed:
                        result = f"[blocked by policy: {decision.reason}]"
                        self._emit(events, Event("blocked", decision.reason, call.name, call.args))
                        if decision.halted:
                            self._emit(events, Event("stop", decision.reason))
                            return RunResult(
                                f"[halted by policy: {decision.reason}]",
                                events,
                                state,
                                messages,
                            )
                    else:
                        self._emit(events, Event("call", "", call.name, call.args))
                        token = CURRENT_STATE.set(state)
                        try:
                            result = tool(**call.args)
                            state.record(tool, call.args, result)
                            self._emit(events, Event("result", result, call.name))
                        except Exception as exc:  # noqa: BLE001 - surface tool errors to the model
                            result = f"[tool error: {exc}]"
                            if tool.source:
                                state.record(tool, call.args, result)
                            self._emit(events, Event("error", result, call.name, call.args))
                        finally:
                            CURRENT_STATE.reset(token)

                messages.append({"role": "tool", "name": call.name, "tool_call_id": call.id, "content": result})

            self._emit(events, Event("stop", f"step limit ({self.max_steps}) reached"))
            return RunResult("[stopped: step limit reached]", events, state, messages)
        finally:
            if hasattr(self.model, "reset"):
                self.model.reset()
