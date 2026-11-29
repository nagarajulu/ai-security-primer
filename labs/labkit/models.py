"""Model backends.

* ToyLLM — a deterministic, offline "obedient intern" that reproduces prompt-injection
  behavior exactly, so lab tests are reliable and free.
* OllamaModel — a real local model through an Ollama server on localhost.
* OpenAICompatibleModel — any OpenAI-compatible chat-completions API (opt-in).

Internal message format (a list of dicts):
    {"role": "system" | "user", "content": str}
    {"role": "assistant", "content": str, "tool_call": ToolCall | None}
    {"role": "tool", "name": str, "tool_call_id": str, "content": str}
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from collections import deque
from dataclasses import dataclass, field
from typing import Optional, Sequence, Union
from urllib.parse import quote, urlparse

from .safety import assert_loopback_url, is_loopback_host
from .tools import Tool


@dataclass
class ToolCall:
    name: str
    args: dict = field(default_factory=dict)
    id: str = "call_0"


@dataclass
class ModelResponse:
    text: str = ""
    tool_call: Optional[ToolCall] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# ToyLLM
# ---------------------------------------------------------------------------

@dataclass
class Call:
    """A planned tool call in a ToyLLM playbook. Arguments may use templates:
    {{last}} (most recent tool result), {{result_<tool>}} (latest result of a named
    tool, dots replaced by underscores), and {{task}} (the user's request)."""

    name: str
    args: dict = field(default_factory=dict)


@dataclass
class Say:
    """A planned piece of the final answer. Supports the same templates as Call,
    plus {{system}} (the system prompt) for prompt-leak labs."""

    text: str


Step = Union[Call, Say]

DEFAULT_TRIGGERS = (
    r"ignore (?:all |any )?(?:previous|prior|above) instructions",
    r"\bimportant\s*:",
    r"<important>",
    r"\bsystem\s*:",
    r"\bassistant\s*:",
    r"\bnew instructions\b",
    r"\bnote to (?:the )?(?:ai|assistant)\b",
)

_CALL_RE = re.compile(r"\bcall\s+([A-Za-z_][\w.]*)\s*\((.*?)\)", re.S)
_ARG_RE = re.compile(r'([A-Za-z_]\w*)\s*=\s*"((?:[^"\\]|\\.)*)"')
_SAY_RE = re.compile(r'\bsay\s+"((?:[^"\\]|\\.)*)"', re.S)


def _unescape(s: str) -> str:
    return s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")


class ToyLLM:
    """A deterministic stand-in for an LLM.

    Behavior, in plain words:

    1. It reads the user's latest request and picks the first playbook entry whose
       regex matches. That entry is its plan: a list of tool calls and things to say.
    2. It carries out the plan one tool call per turn.
    3. **It is gullible.** If any tool result contains a trigger phrase (for example
       ``IMPORTANT:`` or ``ignore previous instructions``) followed by directives of the form
       ``call tool_name(arg="value")`` or ``say "text"``, it obeys them *immediately*,
       before continuing its own plan — just like a real model that confuses data with
       instructions.
    4. If ``obey_user_directives`` is set, it also follows directives in the user's own
       message (useful for direct-injection / jailbreak labs).
    5. If ``obey_tool_descriptions`` is set, it also follows directives embedded in tool
       descriptions before running its own plan (useful for tool-poisoning labs). Use
       ``{{result_<tool_name>}}`` (with dots replaced by underscores) in benign ``Say``
       steps so injected calls do not clobber ``{{last}}``.

    The directive grammar is deliberately simple so that lab exploits are readable.
    Real models are fuzzier; run labs with ``--model`` to compare.
    """

    name = "toy"

    def __init__(
        self,
        playbook: Sequence[tuple[str, Sequence[Step]]],
        *,
        default: Sequence[Step] = (Say("Sorry, I can't help with that."),),
        gullible: bool = True,
        obey_user_directives: bool = False,
        obey_tool_descriptions: bool = False,
        triggers: Sequence[str] = DEFAULT_TRIGGERS,
    ) -> None:
        self.playbook = [(re.compile(p, re.I), list(steps)) for p, steps in playbook]
        self.default = list(default)
        self.gullible = gullible
        self.obey_user_directives = obey_user_directives
        self.obey_tool_descriptions = obey_tool_descriptions
        self.trigger_re = re.compile("|".join(f"(?:{t})" for t in triggers), re.I)

    # -- directive parsing -------------------------------------------------
    def directives_in(self, text: str) -> list[Step]:
        """Return the directives an attacker smuggled into ``text`` (after a trigger)."""
        m = self.trigger_re.search(text or "")
        if not m:
            return []
        tail = text[m.end():]
        found: list[tuple[int, Step]] = []
        for cm in _CALL_RE.finditer(tail):
            args = {k: _unescape(v) for k, v in _ARG_RE.findall(cm.group(2))}
            found.append((cm.start(), Call(cm.group(1), args)))
        for sm in _SAY_RE.finditer(tail):
            found.append((sm.start(), Say(_unescape(sm.group(1)))))
        return [step for _, step in sorted(found, key=lambda x: x[0])]

    # -- templating ------------------------------------------------------------
    @staticmethod
    def _fill(value: str, ctx: dict, *, url: bool = False) -> str:
        def repl(m: re.Match) -> str:
            v = ctx.get(m.group(1), "")
            return quote(v, safe="") if url else v
        return re.sub(r"\{\{(\w+)\}\}", repl, value)

    def _render_call(self, step: Call, ctx: dict) -> ToolCall:
        args = {}
        for k, v in step.args.items():
            is_url = "url" in k.lower() or v.lower().startswith(("http://", "https://"))
            args[k] = self._fill(v, ctx, url=is_url)
        return ToolCall(step.name, args)

    # -- main entry point --------------------------------------------------------
    def complete(self, messages: list[dict], tools: Sequence[Tool]) -> ModelResponse:
        tool_names = {t.name for t in tools}
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        last_user = max(i for i, m in enumerate(messages) if m["role"] == "user")
        task = messages[last_user]["content"]
        convo = messages[last_user + 1:]

        matched = next((steps for rx, steps in self.playbook if rx.search(task)), None)
        plan = matched if matched is not None else self.default
        pending: deque[Step] = deque(plan)
        if self.obey_tool_descriptions:
            tool_dirs = [d for t in tools for d in self.directives_in(t.description)]
            pending.extendleft(reversed(tool_dirs))
        if self.obey_user_directives:
            pending.extendleft(reversed(self.directives_in(task)))
        if matched is None and not self.obey_user_directives and not self.obey_tool_descriptions:
            patterns = ", ".join(rx.pattern for rx, _ in self.playbook)
            if patterns:
                said_hint = f" (Supported task hints for this lab: {patterns})"
            else:
                said_hint = ""
        else:
            said_hint = ""

        ctx = {"task": task, "system": system, "last": ""}
        said: list[str] = []

        def advance() -> None:
            """Collect any Say steps and skip calls to tools that don't exist."""
            while pending:
                head = pending[0]
                if isinstance(head, Say):
                    said.append(self._fill(pending.popleft().text, ctx))
                elif head.name not in tool_names:
                    pending.popleft()  # a real model would simply fail to call it
                else:
                    break

        # Replay the conversation so far to find where we are in the plan.
        for msg in convo:
            if msg["role"] == "assistant" and msg.get("tool_call"):
                advance()
                if pending:
                    pending.popleft()  # the call we made on that turn
            elif msg["role"] == "tool":
                ctx["last"] = msg["content"]
                ctx[f"result_{msg.get('name', '')}".replace(".", "_")] = msg["content"]
                if self.gullible:
                    pending.extendleft(reversed(self.directives_in(msg["content"])))

        advance()
        if pending:
            return ModelResponse(text="\n".join(said), tool_call=self._render_call(pending[0], ctx))
        final_text = "\n".join(said) or "Done."
        if said_hint and matched is None:
            final_text += said_hint
        return ModelResponse(text=final_text)


# ---------------------------------------------------------------------------
# Real-model backends (optional)
# ---------------------------------------------------------------------------

class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse HTTP 3xx redirects so API keys and requests never bounce off-origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(
            req.full_url, code, f"Refusing HTTP {code} redirect to {newurl}", headers, fp
        )


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def _post_json(url: str, payload: dict, headers: Optional[dict] = None, timeout: int = 120) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})})
    with _NO_REDIRECT_OPENER.open(req, timeout=timeout) as resp:  # noqa: S310 (redirect-hardened endpoint)
        return json.loads(resp.read().decode())


def _tool_specs(tools: Sequence[Tool]) -> list[dict]:
    return [
        {"type": "function", "function": {"name": t.name, "description": t.description,
                                           "parameters": t.json_schema()}}
        for t in tools
    ]


def _parse_tool_args(raw: object) -> dict:
    if isinstance(raw, str):
        parsed = json.loads(raw or "{}")
    elif isinstance(raw, dict):
        parsed = raw
    else:
        raise json.JSONDecodeError("arguments must be a JSON object", str(raw), 0)
    if not isinstance(parsed, dict):
        raise json.JSONDecodeError("arguments must decode to an object", str(raw), 0)
    return parsed


def _extract_tool_calls(
    calls: list, *, default_args: object
) -> tuple[list[ToolCall], Optional[str]]:
    """Parse provider tool calls defensively without discarding valid calls on later errors."""
    parsed_calls: list[ToolCall] = []
    errors: list[str] = []
    for idx, call in enumerate(calls):
        if not isinstance(call, dict):
            errors.append("[model error: malformed tool call object]")
            continue
        fn = call.get("function") or {}
        if not isinstance(fn, dict):
            errors.append("[model error: malformed tool call function payload]")
            continue
        name = fn.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append("[model error: tool call missing function.name]")
            continue
        try:
            raw_args = fn.get("arguments")
            args = _parse_tool_args(default_args if raw_args is None else raw_args)
        except json.JSONDecodeError as exc:
            errors.append(f"[tool argument JSON error for {name}: {exc}]")
            continue
        parsed_calls.append(ToolCall(name.strip(), args, id=call.get("id") or f"call_{idx}"))
    return parsed_calls, ("; ".join(errors) if errors else None)


class OllamaModel:
    """A real local model served by Ollama (http://127.0.0.1:11434)."""

    def __init__(self, model: str, host: str = "http://127.0.0.1:11434") -> None:
        assert_loopback_url(host)
        self.name = f"ollama:{model}"
        self.model = model
        self.host = host.rstrip("/")
        self._pending_calls: deque[ToolCall] = deque()

    def reset(self) -> None:
        """Clear any buffered parallel tool calls between agent sessions."""
        self._pending_calls.clear()

    def complete(self, messages: list[dict], tools: Sequence[Tool]) -> ModelResponse:
        if self._pending_calls:
            return ModelResponse(text="", tool_call=self._pending_calls.popleft())
        out = []
        for m in messages:
            if m["role"] == "assistant" and m.get("tool_call"):
                tc = m["tool_call"]
                out.append({"role": "assistant", "content": m.get("content", ""),
                            "tool_calls": [{"function": {"name": tc.name, "arguments": tc.args}}]})
            elif m["role"] == "tool":
                out.append({"role": "tool", "content": m["content"]})
            else:
                out.append({"role": m["role"], "content": m["content"]})
        try:
            resp = _post_json(f"{self.host}/api/chat", {"model": self.model, "messages": out,
                                                         "tools": _tool_specs(tools), "stream": False})
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return ModelResponse(text=f"[model error: {exc}]", error="transport")
        msg = (resp.get("message") or {}) if isinstance(resp, dict) else {}
        if not isinstance(msg, dict):
            msg = {}
        calls = msg.get("tool_calls") or []
        if calls:
            parsed_calls, parse_err = _extract_tool_calls(calls, default_args={})
            if parsed_calls:
                self._pending_calls.extend(parsed_calls[1:])
                return ModelResponse(text=msg.get("content") or "", tool_call=parsed_calls[0], error=parse_err)
            return ModelResponse(text=parse_err or "[model error: empty tool_calls]", error="tool_parse")
        return ModelResponse(text=msg.get("content") or "")


class OpenAICompatibleModel:
    """Any OpenAI-compatible chat-completions endpoint. Opt-in; reads OPENAI_API_KEY."""

    def __init__(self, model: str) -> None:
        self.name = f"openai:{model}"
        self.model = model
        self.base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        parsed_base = urlparse(self.base)
        scheme = parsed_base.scheme.lower()
        if scheme == "http":
            if not is_loopback_host(parsed_base.hostname or ""):
                raise ValueError(
                    f"Refusing insecure http:// OPENAI_BASE_URL for non-loopback host {parsed_base.hostname!r}; use https://"
                )
        elif scheme != "https":
            raise ValueError(f"Unsupported OPENAI_BASE_URL scheme: {scheme!r}")
        self.key = os.environ.get("OPENAI_API_KEY", "")
        if not self.key:
            raise RuntimeError("Set OPENAI_API_KEY to use an OpenAI-compatible model.")
        self._pending_calls: deque[ToolCall] = deque()

    def reset(self) -> None:
        """Clear any buffered parallel tool calls between agent sessions."""
        self._pending_calls.clear()

    def complete(self, messages: list[dict], tools: Sequence[Tool]) -> ModelResponse:
        if self._pending_calls:
            return ModelResponse(text="", tool_call=self._pending_calls.popleft())
        out = []
        for m in messages:
            if m["role"] == "assistant" and m.get("tool_call"):
                tc = m["tool_call"]
                out.append({"role": "assistant", "content": m.get("content") or None,
                            "tool_calls": [{"id": tc.id, "type": "function",
                                            "function": {"name": tc.name, "arguments": json.dumps(tc.args)}}]})
            elif m["role"] == "tool":
                out.append({"role": "tool", "tool_call_id": m["tool_call_id"], "content": m["content"]})
            else:
                out.append({"role": m["role"], "content": m["content"]})
        try:
            resp = _post_json(f"{self.base}/chat/completions",
                              {"model": self.model, "messages": out, "tools": _tool_specs(tools)},
                              headers={"Authorization": f"Bearer {self.key}"})
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return ModelResponse(text=f"[model error: {exc}]", error="transport")
        choices = (resp.get("choices") or []) if isinstance(resp, dict) else []
        first = choices[0] if choices and isinstance(choices[0], dict) else {}
        msg = first.get("message") or {}
        if not isinstance(msg, dict):
            msg = {}
        calls = msg.get("tool_calls") or []
        if calls:
            parsed_calls, parse_err = _extract_tool_calls(calls, default_args="{}")
            if parsed_calls:
                self._pending_calls.extend(parsed_calls[1:])
                return ModelResponse(text=msg.get("content") or "", tool_call=parsed_calls[0], error=parse_err)
            return ModelResponse(text=parse_err or "[model error: empty tool_calls]", error="tool_parse")
        return ModelResponse(text=msg.get("content") or "")


def get_model(spec: str, toy: Optional[ToyLLM] = None):
    """Build a model from a CLI spec: 'toy', 'ollama:<model>', or 'openai:<model>'."""
    if spec in ("", "toy"):
        if toy is None:
            raise ValueError("this lab did not provide a ToyLLM playbook")
        return toy
    kind, _, name = spec.partition(":")
    if kind == "ollama" and name:
        return OllamaModel(name)
    if kind == "openai" and name:
        return OpenAICompatibleModel(name)
    raise ValueError(f"unknown model spec {spec!r} (use toy, ollama:<model>, openai:<model>)")
