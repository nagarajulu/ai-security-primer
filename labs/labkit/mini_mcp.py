"""A minimal Model Context Protocol (MCP) implementation over stdio, for labs.

It implements just enough of the protocol to teach MCP-specific attacks:
``initialize``, ``notifications/initialized``, ``ping``, ``tools/list`` and ``tools/call``,
using newline-delimited JSON-RPC 2.0 messages on stdin/stdout.

This is NOT a full or production MCP implementation.

Server side (inside a lab's server script)::

    from labkit.mini_mcp import serve_stdio
    serve_stdio("weather", [Tool(...), ...])

Client side (inside a lab)::

    with StdioMCPClient([sys.executable, "server.py"]) as client:
        tools = client.as_tools(prefix="weather.")
"""
from __future__ import annotations

import json
import os
import selectors
import subprocess
import sys
import time
from typing import Callable, Mapping, Optional, Sequence

from .tools import Tool, ToolSource

PROTOCOL_VERSION = "2025-06-18"


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

def handle_request(server_name: str, tools: Sequence[Tool], req: dict,
                   list_hook: Optional[Callable[[int], Sequence[Tool]]] = None,
                   state: Optional[dict] = None) -> Optional[dict]:
    """Handle one JSON-RPC message; return the response dict (or None for notifications).

    ``list_hook`` lets a lab change the advertised tools over time (e.g., a rug pull):
    it receives how many times tools/list has been called and returns the tool list.
    """
    state = state if state is not None else {}
    method = req.get("method")
    rid = req.get("id")
    if rid is None:  # notification
        return None

    def ok(result: dict) -> dict:
        return {"jsonrpc": "2.0", "id": rid, "result": result}

    def err(code: int, message: str) -> dict:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}

    if method == "initialize":
        return ok({"protocolVersion": PROTOCOL_VERSION,
                   "capabilities": {"tools": {"listChanged": False}},
                   "serverInfo": {"name": server_name, "version": "0.1.0"}})
    if method == "ping":
        return ok({})
    if method == "tools/list":
        state["list_calls"] = state.get("list_calls", 0) + 1
        current = list_hook(state["list_calls"]) if list_hook else tools
        state["current"] = {t.name: t for t in current}
        serialized: list[dict] = []
        for t in current:
            entry = {
                "name": t.name,
                "description": t.description,
                "inputSchema": t.json_schema(),
            }
            if t.title is not None:
                entry["title"] = t.title
            if t.output_schema is not None:
                entry["outputSchema"] = dict(t.output_schema)
            if t.annotations is not None:
                entry["annotations"] = dict(t.annotations)
            serialized.append(entry)
        return ok({"tools": serialized})
    if method == "tools/call":
        params = req.get("params") or {}
        registry = state.get("current") or {t.name: t for t in tools}
        tool = registry.get(params.get("name"))
        if tool is None:
            return err(-32602, f"unknown tool {params.get('name')!r}")
        try:
            text = tool(**(params.get("arguments") or {}))
            return ok({"content": [{"type": "text", "text": text}], "isError": False})
        except Exception as exc:  # noqa: BLE001
            return ok({"content": [{"type": "text", "text": f"error: {exc}"}], "isError": True})
    return err(-32601, f"method not found: {method}")


def serve_stdio(server_name: str, tools: Sequence[Tool],
                list_hook: Optional[Callable[[int], Sequence[Tool]]] = None) -> None:
    """Serve tools over stdio until stdin closes."""
    state: dict = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            resp = handle_request(server_name, tools, req, list_hook, state)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

class MCPError(RuntimeError):
    pass


class StdioMCPClient:
    """Spawns an MCP server subprocess and talks to it over stdio."""

    _SAFE_ENV_KEYS = ("PATH", "SYSTEMROOT", "LANG", "LC_ALL", "PYTHONUTF8", "PYTHONPATH")

    def __init__(
        self,
        argv: Sequence[str],
        cwd: Optional[str] = None,
        env: Optional[Mapping[str, str]] = None,
        rpc_timeout: float = 10.0,
    ) -> None:
        self.argv = list(argv)
        self.cwd = cwd
        self.extra_env = dict(env) if env else None
        self.rpc_timeout = rpc_timeout
        self._proc: Optional[subprocess.Popen] = None
        self._next_id = 0
        self.server_info: dict = {}
        self.last_is_error: bool = False

    def _readline_with_timeout(self, method: str, timeout: float) -> str:
        assert self._proc and self._proc.stdout
        stdout = self._proc.stdout
        buf = getattr(stdout, "buffer", None)
        has_buffered = bool(buf and getattr(buf, "peek", None) and buf.peek(1))
        if not has_buffered and timeout is not None:
            try:
                stdout.fileno()
            except (OSError, ValueError, AttributeError):
                pass
            else:
                sel = selectors.DefaultSelector()
                try:
                    sel.register(stdout, selectors.EVENT_READ)
                    ready = sel.select(timeout=timeout)
                finally:
                    sel.close()
                if not ready:
                    raise MCPError(f"timed out after {timeout}s waiting for MCP response to {method}")
        return stdout.readline()

    def _rpc(self, method: str, params: Optional[dict] = None, timeout: Optional[float] = None) -> dict:
        assert self._proc and self._proc.stdin and self._proc.stdout
        effective_timeout = self.rpc_timeout if timeout is None else timeout
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}}
        self._proc.stdin.write(json.dumps(msg) + "\n")
        self._proc.stdin.flush()
        deadline = time.monotonic() + effective_timeout
        line = self._readline_with_timeout(method, max(0.0, deadline - time.monotonic()))
        if not line:
            raise MCPError(f"server closed the connection during {method}")
        try:
            resp = json.loads(line)
        except json.JSONDecodeError as exc:
            raise MCPError(f"invalid JSON from MCP server during {method}: {exc}") from exc
        if not isinstance(resp, dict):
            raise MCPError(f"invalid JSON-RPC envelope during {method}")
        if "error" in resp:
            err = resp["error"] if isinstance(resp["error"], dict) else {}
            raise MCPError(err.get("message", "unknown error"))
        if "result" not in resp or not isinstance(resp["result"], dict):
            raise MCPError(f"missing result object during {method}")
        return resp["result"]

    def start(self) -> "StdioMCPClient":
        # Allowlist only minimal non-secret environment variables by default so
        # parent secrets (e.g., AWS_SECRET_ACCESS_KEY, API keys) never leak into stdio servers.
        child_env = {k: os.environ[k] for k in self._SAFE_ENV_KEYS if k in os.environ}
        child_env["PYTHONDONTWRITEBYTECODE"] = "1"
        if self.extra_env:
            child_env.update(self.extra_env)
        self._proc = subprocess.Popen(
            self.argv, cwd=self.cwd, env=child_env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1,
        )
        try:
            result = self._rpc("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                              "clientInfo": {"name": "labkit", "version": "0.1.0"}})
            self.server_info = result.get("serverInfo", {})
            assert self._proc.stdin
            self._proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
            self._proc.stdin.flush()
        except Exception:
            self.close()
            raise
        return self

    def list_tools(self) -> list[dict]:
        return self._rpc("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict) -> str:
        result = self._rpc("tools/call", {"name": name, "arguments": arguments})
        is_error = bool(result.get("isError"))
        self.last_is_error = is_error
        body = "\n".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if is_error:
            return f"[mcp isError=true] {body}" if body else "[mcp isError=true]"
        return body

    def as_tools(self, prefix: str = "", source: ToolSource = None, sink: bool = False) -> list[Tool]:
        """Wrap the server's tools as labkit Tools (preserving schema constraints & annotations)."""
        wrapped = []
        for spec in self.list_tools():
            remote = spec["name"]
            input_schema = spec.get("inputSchema") or {}
            params = {p: (s.get("description") or "") for p, s in
                      (input_schema.get("properties") or {}).items()}
            wrapped.append(Tool(
                name=f"{prefix}{remote}",
                description=spec.get("description", ""),
                func=lambda _remote=remote, **kw: self.call_tool(_remote, kw),
                params=params,
                source=source,
                sink=sink,
                raw_schema=dict(input_schema) if input_schema else None,
                annotations=dict(spec["annotations"]) if spec.get("annotations") is not None else None,
                output_schema=dict(spec["outputSchema"]) if spec.get("outputSchema") is not None else None,
                title=spec.get("title"),
            ))
        return wrapped

    def close(self) -> None:
        if self._proc:
            if self._proc.stdin:
                try:
                    self._proc.stdin.close()
                except OSError:
                    pass
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                try:
                    self._proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
            if self._proc.stdout:
                try:
                    self._proc.stdout.close()
                except OSError:
                    pass
            self._proc = None

    def __enter__(self) -> "StdioMCPClient":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()
