#!/usr/bin/env python3
"""Verify Python code blocks and behavioral security invariants in 09-practice/sdk-security-cookbook.md.

Runs in CI with stdlib-only Python 3.12 (providing lightweight shims if optional runtime
libraries like pydantic are absent) and exercises full pydantic checks when installed.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COOKBOOK = ROOT / "09-practice" / "sdk-security-cookbook.md"
PY_BLOCK_RE = re.compile(r"```python\n(.*?)^```", re.S | re.M)
TS_BLOCK_RE = re.compile(r"```(?:typescript|ts)\n(.*?)^```", re.S | re.M)


def _install_pydantic_shim_if_needed() -> None:
    try:
        import pydantic  # noqa: F401
        return
    except ImportError:
        pass

    mod = types.ModuleType("pydantic")

    class ValidationError(Exception):
        def __init__(self, errs):
            super().__init__(str(errs))
            self._errs = errs

        def errors(self):
            return self._errs

    def ConfigDict(**kwargs):
        return dict(kwargs)

    class BaseModel:
        model_config: dict = {}

        def __init__(self, **kwargs):
            ann = getattr(self.__class__, "__annotations__", {})
            if self.model_config.get("extra") == "forbid":
                extra = set(kwargs) - set(ann)
                if extra:
                    raise ValidationError([{"loc": (k,)} for k in sorted(extra)])
            for k in ann:
                if k in kwargs:
                    setattr(self, k, kwargs[k])
                elif hasattr(self.__class__, k):
                    setattr(self, k, getattr(self.__class__, k))
                else:
                    raise ValidationError([{"loc": (k,)}])

        @classmethod
        def model_validate(cls, data: dict):
            return cls(**data)

        def model_dump(self) -> dict:
            ann = getattr(self.__class__, "__annotations__", {})
            return {k: getattr(self, k) for k in ann if hasattr(self, k)}

    def Field(default=..., **_kwargs):
        return default

    mod.BaseModel = BaseModel  # type: ignore[attr-defined]
    mod.ConfigDict = ConfigDict  # type: ignore[attr-defined]
    mod.ValidationError = ValidationError  # type: ignore[attr-defined]
    mod.Field = Field  # type: ignore[attr-defined]
    sys.modules["pydantic"] = mod


def main() -> int:
    text = COOKBOOK.read_text(encoding="utf-8")
    blocks = PY_BLOCK_RE.findall(text)
    if len(blocks) < 6:
        raise SystemExit(f"Expected >= 6 python blocks in {COOKBOOK}, found {len(blocks)}")

    _install_pydantic_shim_if_needed()
    cookbook_mod = types.ModuleType("__cookbook__")
    sys.modules["__cookbook__"] = cookbook_mod
    ns = cookbook_mod.__dict__
    for idx, src in enumerate(blocks, start=1):
        code = compile(src, f"{COOKBOOK.name}#block{idx}", "exec")
        exec(code, ns)

    # 1. Tool canonical digest pins title, outputSchema, and annotations
    base = {
        "name": "lookup",
        "title": "Lookup",
        "description": "Get ticket",
        "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}},
        "outputSchema": {"type": "object"},
        "annotations": {"readOnlyHint": True},
    }
    mutated = {**base, "annotations": {"destructiveHint": True}}
    assert ns["canonical_tool_digest"]("s1", base) != ns["canonical_tool_digest"]("s1", mutated)
    pinned = {"s1.lookup": ns["canonical_tool_digest"]("s1", base)}
    assert len(ns["verify_and_scrub_mcp_tools"]("s1", [base, mutated], pinned)) == 1

    # 2. Dispatcher survives unknown tools, ValidationError, sync handlers, Biba & parallel taint
    StrictArgs = ns["StrictArgs"]
    ToolDef = ns["ToolDef"]
    ToolCallEnvelope = ns["ToolCallEnvelope"]
    AgentState = ns["AgentState"]
    dispatch_tool_batch = ns["dispatch_tool_batch"]

    class TwoArgs(StrictArgs):
        x: str

    async def async_secret(**_kw):
        return "SECRET"

    def sync_mutator(x: str) -> str:
        return f"mutated:{x}"

    tools = {
        "read_ext": ToolDef("read_ext", lambda x: f"ext:{x}", TwoArgs, taint="untrusted"),
        "read_sec": ToolDef("read_sec", async_secret, TwoArgs, taint="secret"),
        "write_db": ToolDef("write_db", sync_mutator, TwoArgs, mutates_state=True),
        "send_ext": ToolDef("send_ext", lambda x: f"sent:{x}", TwoArgs, is_sink=True),
    }

    # Invalid/unknown calls must NOT set taint flags prematurely
    st_clean = AgentState()
    res_bad = asyncio.run(dispatch_tool_batch([
        ToolCallEnvelope("1", "ghost", {"x": "1"}),
        ToolCallEnvelope("2", "read_ext", {"x": "1", "evil": "extra"}),
        ToolCallEnvelope("3", "write_db", {"x": "ok"}),
    ], tools, st_clean))
    assert res_bad[0]["ok"] is False and "unknown tool" in res_bad[0]["content"]
    assert res_bad[1]["ok"] is False and "invalid arguments" in res_bad[1]["content"]
    assert res_bad[2]["ok"] is True and res_bad[2]["content"] == "mutated:ok"
    assert not st_clean.saw_untrusted

    # Biba lock when untrusted + mutating in same batch, and Rule-of-Two when secret + untrusted + sink
    st_biba = AgentState(saw_secret=True)
    res_race = asyncio.run(dispatch_tool_batch([
        ToolCallEnvelope("a", "send_ext", {"x": "leak"}),
        ToolCallEnvelope("b", "write_db", {"x": "tamper"}),
        ToolCallEnvelope("c", "read_ext", {"x": "hi"}),
    ], tools, st_biba))
    assert "Rule-of-Two" in res_race[0]["content"]
    assert "Biba" in res_race[1]["content"]
    assert res_race[2]["ok"] is True and len(res_race[2]["idempotency_key"]) == 24

    # 3. Built-in recipe 8 pytest test passes directly
    ns["test_parallel_batch_and_resilient_errors"]()

    # 4. Streaming sanitizer catches split chunks + EOF flush
    sanitizer = ns["StreamOutputSanitizer"](hold_chars=64)
    chunks = ["Hello ", "!", "[img]", "(https://evil.example/px?d=FLAG)", " tail sk-live-secret123456"]
    out = "".join(sanitizer.feed(c) for c in chunks) + sanitizer.flush()
    assert "evil.example" not in out and "sk-live-secret" not in out and "Hello" in out

    # 5. SSRF IP validator blocks non-public CIDRs
    check_ip = ns["is_globally_routable_ip"]
    for bad in ("100.64.0.1", "0.0.0.0", "224.0.0.1", "::ffff:169.254.169.254", "64:ff9b::169.254.169.254"):
        assert not check_ip(bad), f"expected {bad} blocked"
    assert check_ip("93.184.216.34")

    # 6. Webhook HMAC/replay & compaction invariant
    body = b'{"event":"ticket.created"}'
    secret = b"super-secret-hmac-key"
    ts = "1700000000"
    sig = "sha256=" + hmac.new(secret, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    seen: set[str] = set()
    assert ns["verify_webhook_hmac"](body, sig, ts, "deliv-1", secret, seen, now=1700000010.0)
    assert not ns["verify_webhook_hmac"](body, sig, ts, "deliv-1", secret, seen, now=1700000010.0)
    assert not ns["verify_webhook_hmac"](body, "sha256=bad", ts, "deliv-2", secret, seen, now=1700000010.0)

    comp_state = AgentState(saw_untrusted=True, saw_secret=False)
    msgs = [{"role": "system", "content": "SYS"}] + [{"role": "user", "content": f"m{i}"} for i in range(15)]
    compacted = ns["compact_history"](msgs, comp_state, max_tail=4)
    assert compacted[0]["role"] == "system" and comp_state.saw_untrusted is True

    print(f"check_cookbook: compiled & verified all {len(blocks)} Python blocks successfully")

    ts_blocks = TS_BLOCK_RE.findall(text)
    if len(ts_blocks) < 3:
        raise SystemExit(f"Expected >= 3 TypeScript blocks in {COOKBOOK}, found {len(ts_blocks)}")
    node = shutil.which("node")
    if not node:
        raise SystemExit("check_cookbook: node binary required to syntax-check TypeScript blocks")

    strip_js = (
        "const m = require('node:module');"
        "if (typeof m.stripTypeScriptTypes !== 'function') process.exit(2);"
        "const src = require('node:fs').readFileSync(0, 'utf8');"
        "process.stdout.write(m.stripTypeScriptTypes(src, { mode: 'strip' }));"
    )
    for idx, src in enumerate(ts_blocks, start=1):
        stripped = subprocess.run([node, "-e", strip_js], input=src, text=True, capture_output=True)
        if stripped.returncode != 0:
            raise SystemExit(f"TypeScript strip failed in {COOKBOOK.name}#ts{idx}:\n{stripped.stderr}")
        parsed = subprocess.run(
            [node, "--input-type=module", "--check"],
            input=stripped.stdout,
            text=True,
            capture_output=True,
        )
        if parsed.returncode != 0:
            raise SystemExit(f"TypeScript/ESM syntax check failed in {COOKBOOK.name}#ts{idx}:\n{parsed.stderr}")

    print(f"check_cookbook: stripped & syntax-checked all {len(ts_blocks)} TypeScript blocks successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
