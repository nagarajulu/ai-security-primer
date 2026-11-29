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
import subprocess
import sys
from typing import Callable, Mapping, Optional, Sequence

from .tools import Tool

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
        return ok({"tools": [{"name": t.name, "description": t.description,
                              "inputSchema": t.json_schema()} for t in current]})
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
    ) -> None:
        self.argv = list(argv)
        self.cwd = cwd
        self.extra_env = dict(env) if env else None
        self._proc: Optional[subprocess.Popen] = None
        self._next_id = 0
        self.server_info: dict = {}

    def _rpc(self, method: str, params: Optional[dict] = None) -> dict:
        assert self._proc and self._proc.stdin and self._proc.stdout
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}}
        self._proc.stdin.write(json.dumps(msg) + "\n")
        self._proc.stdin.flush()
        line = self._proc.stdout.readline()
        if not line:
            raise MCPError(f"server closed the connection during {method}")
        resp = json.loads(line)
        if "error" in resp:
            raise MCPError(resp["error"].get("message", "unknown error"))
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
        result = self._rpc("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                          "clientInfo": {"name": "labkit", "version": "0.1.0"}})
        self.server_info = result.get("serverInfo", {})
        assert self._proc.stdin
        self._proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self._proc.stdin.flush()
        return self

    def list_tools(self) -> list[dict]:
        return self._rpc("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict) -> str:
        result = self._rpc("tools/call", {"name": name, "arguments": arguments})
        return "\n".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")

    def as_tools(self, prefix: str = "", source: Optional[str] = None, sink: bool = False) -> list[Tool]:
        """Wrap the server's tools as labkit Tools (optionally namespaced with a prefix)."""
        wrapped = []
        for spec in self.list_tools():
            remote = spec["name"]
            params = {p: (s.get("description") or "") for p, s in
                      (spec.get("inputSchema", {}).get("properties") or {}).items()}
            wrapped.append(Tool(
                name=f"{prefix}{remote}",
                description=spec.get("description", ""),
                func=lambda _remote=remote, **kw: self.call_tool(_remote, kw),
                params=params, source=source, sink=sink,
            ))
        return wrapped

    def close(self) -> None:
        if self._proc:
            if self._proc.stdin:
                self._proc.stdin.close()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
            if self._proc.stdout:
                self._proc.stdout.close()
            self._proc = None

    def __enter__(self) -> "StdioMCPClient":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()
