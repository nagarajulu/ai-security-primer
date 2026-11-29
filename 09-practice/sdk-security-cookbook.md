<!-- asp:meta id=X09 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# SDK & framework security cookbook

> **ASP-X09** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Understanding the Policy Enforcement Point (`K14`) abstractly is one thing; wiring it cleanly into `Vercel AI SDK`, `FastMCP`, `LangGraph`, `OpenAI` / `Anthropic` SDK loops, or outbound HTTP clients in this week's sprint is another.** Copy these eight minimal, verified recipes to enforce **step-level batch taint tracking & Biba integrity (`K13`)**, **`extra="forbid"` strict schemas with sanitized retries (`K15`, `K23`)**, **MCP `Origin`/`Bearer`/`Mcp-Session-Id` + RFC 8785 JCS manifest pinning (`D07`, `K16`)**, **streaming lookbehind sanitization (`K21`, `K19`)**, **DNS-pinned HTTPS egress (`K18`)**, **webhook replay guards**, and **deterministic `<90s` CI tests (`K29`)**.

## 🧠 Everyday analogy

Think of this page as an **electrical wiring diagram for standard circuit breakers**: instead of re-inventing Ohm's law from scratch for every framework, drop the exact interceptor wrapper in front of your SDK's tool dispatch hook so every downstream call inherits taint, timeout, schema validation, and idempotency guarantees automatically.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    SDK["⚙️ Framework Loop<br/>Vercel AI / LangGraph / FastMCP"]:::untrusted --> Wrap{"🟨 SDK PEP Wrapper<br/>Pre-Taint & Schema"}:::control
    Wrap -->|"ALLOW + timeout + idempotency"| API["🟩 Scoped API / DB"]:::trusted
    Wrap -->|"DENY or taint lock"| Stop["🛡️ Isolated Error"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Every major agent SDK exposes a step preparation hook, tool execution wrapper, or HTTP middleware boundary where deterministic policy enforcement fits cleanly without altering your model prompts.

## Copy-pasteable framework patterns

### 1 · TypeScript: `Vercel AI SDK` (`ai@^5`, `zod@^4`) batch pre-tainting + Biba (`K13`, `K15`)

> [!NOTE]
> Written for `ai@^5` (`inputSchema`) and `zod@^4` (`z.strictObject`). On `ai@^4` rename `inputSchema` to `parameters`; on `zod@^3` use `z.object(shape).strict()`.

Checking `state.sawUntrusted` solely inside each tool's async `execute()` creates a **parallel-tool TOCTOU race (`P05`)** when an LLM emits `[read_untrusted, send_email]` in one turn. Pre-taint every step batch *before* executing handlers, pass explicit descriptions, enforce `AbortSignal.timeout`, and enforce Biba write-integrity (`mutatesState && state.sawUntrusted`):

```ts
import { tool } from "ai";
import { z } from "zod";

export interface SessionTaint {
  sawUntrusted: boolean;
  sawSecret: boolean;
}

export interface ToolPolicyMeta {
  taint?: "untrusted" | "secret" | "clean";
  isSink?: boolean;
  mutatesState?: boolean;
}

export function preTaintTurnBatch(
  plannedCalls: ReadonlyArray<{ toolName: string }>,
  registry: Record<string, ToolPolicyMeta>,
  state: SessionTaint,
): void {
  for (const call of plannedCalls) {
    const meta = registry[call.toolName];
    if (!meta) continue;
    if (meta.taint === "untrusted") state.sawUntrusted = true;
    if (meta.taint === "secret") state.sawSecret = true;
  }
}

export function guardedTool<TShape extends z.ZodRawShape, TOut>(opts: {
  name: string;
  description: string;
  shape: TShape;
  state: SessionTaint;
  meta: ToolPolicyMeta;
  timeoutMs?: number;
  handler: (args: z.infer<z.ZodObject<TShape>>, signal: AbortSignal) => Promise<TOut>;
}) {
  return tool({
    description: opts.description,
    inputSchema: z.strictObject(opts.shape),
    execute: async (rawArgs) => {
      if (opts.meta.taint === "untrusted") opts.state.sawUntrusted = true;
      if (opts.meta.taint === "secret") opts.state.sawSecret = true;

      if (opts.meta.isSink && opts.state.sawUntrusted && opts.state.sawSecret) {
        return { blocked: true, reason: `Rule-of-Two sink lock (${opts.name})` };
      }
      if (opts.meta.mutatesState && opts.state.sawUntrusted) {
        return { blocked: true, reason: `Biba integrity lock (${opts.name})` };
      }
      const parsed = z.strictObject(opts.shape).safeParse(rawArgs);
      if (!parsed.success) {
        return { blocked: true, reason: "Invalid tool arguments" };
      }
      const signal = AbortSignal.timeout(opts.timeoutMs ?? 8000);
      return await opts.handler(parsed.data, signal);
    },
  });
}

// Wire preTaintTurnBatch inside prepareStep() or turn dispatcher BEFORE parallel tool execution:
export function makeStepGuard(registry: Record<string, ToolPolicyMeta>, state: SessionTaint) {
  return ({ steps }: { steps: Array<{ toolCalls?: Array<{ toolName: string }> }> }) => {
    const latestCalls = steps.at(-1)?.toolCalls ?? [];
    preTaintTurnBatch(latestCalls, registry, state);
    return {};
  };
}
```

### 2 · TypeScript: Streamable HTTP `/mcp` middleware (`D07`, `S08`, `A11`)

Never pass arbitrary-length headers directly into `crypto.timingSafeEqual` (Node throws `RangeError` -> HTTP 500 DoS if byte lengths differ), never allow `Mcp-Session-Id` omission post-initialize, and bind sessions to a cryptographic random nonce `sid` (`sid.mac`) plus optional SSE `Last-Event-ID` cursor ownership:

```ts
import crypto from "node:crypto";

const SESSION_HMAC_KEY = process.env.SESSION_HMAC_KEY ?? "";
if (Buffer.byteLength(SESSION_HMAC_KEY, "utf8") < 32) {
  throw new Error("Startup abort: SESSION_HMAC_KEY must be set (>= 32 bytes)");
}

const ALLOWED_ORIGINS = new Set(["https://app.company.internal"]);
const ALLOWED_HOSTS = new Set(["mcp.company.internal", "127.0.0.1:8787"]);
const ISSUED_SESSIONS = new Map<string, { sub: string; tenantId: string; lastEventId?: string }>();

export interface VerifiedClaims {
  sub: string;
  tenantId: string;
}

// Implement using e.g. `jose` jwtVerify(token, JWKS, { issuer, audience })
export async function verifyJwt(token: string, expectedAudience: string): Promise<VerifiedClaims> {
  if (!token || !expectedAudience) throw new Error("Invalid token parameters");
  throw new Error("Wire your JWKS verifier here");
}

function signSessionBinding(sid: string, claims: VerifiedClaims): string {
  const mac = crypto
    .createHmac("sha256", SESSION_HMAC_KEY)
    .update(`${sid}:${claims.tenantId}:${claims.sub}`)
    .digest("hex");
  return `${sid}.${mac}`;
}

function safeEqualUtf8(a: string, b: string): boolean {
  const bufA = Buffer.from(a, "utf8");
  const bufB = Buffer.from(b, "utf8");
  if (bufA.length !== bufB.length) return false;
  return crypto.timingSafeEqual(bufA, bufB);
}

export async function mcpSecurityMiddleware(req: any, res: any, next: () => void, jwtVerifier = verifyJwt) {
  const origin = req.headers.origin;
  if (origin && !ALLOWED_ORIGINS.has(String(origin).toLowerCase())) {
    return res.status(403).end("Forbidden origin");
  }
  const host = String(req.headers.host ?? "").trim().toLowerCase();
  if (!ALLOWED_HOSTS.has(host)) {
    return res.status(403).end("Invalid Host (DNS rebinding guard)");
  }

  const authHeader = String(req.headers.authorization ?? "");
  const bearerMatch = /^Bearer\s+(\S+)$/i.exec(authHeader);
  if (!bearerMatch) {
    return res.status(401).end("Missing Bearer token");
  }

  let claims: VerifiedClaims;
  try {
    claims = await jwtVerifier(bearerMatch[1], "https://mcp.company.internal");
  } catch {
    return res.status(401).end("Invalid token or audience (RFC 8707)");
  }

  const rpcMethod = req.body?.method;
  if (rpcMethod === "initialize") {
    const sid = crypto.randomBytes(16).toString("hex");
    ISSUED_SESSIONS.set(sid, { sub: claims.sub, tenantId: claims.tenantId });
    res.setHeader("Mcp-Session-Id", signSessionBinding(sid, claims));
    req.mcpPrincipal = { ...claims, sid };
    return next();
  }

  const rawSession = String(req.headers["mcp-session-id"] ?? "");
  if (!rawSession.includes(".")) {
    return res.status(401).end("Missing or malformed Mcp-Session-Id");
  }
  const [sid] = rawSession.split(".", 1);
  const expectedToken = signSessionBinding(sid, claims);
  const owned = ISSUED_SESSIONS.get(sid);
  if (!owned || !safeEqualUtf8(rawSession, expectedToken)) {
    return res.status(403).end("Session binding mismatch");
  }
  const lastEventId = req.headers["last-event-id"];
  if (lastEventId && owned.lastEventId && !safeEqualUtf8(String(lastEventId), owned.lastEventId)) {
    return res.status(403).end("Unauthorized SSE Last-Event-ID stream cursor");
  }
  req.mcpPrincipal = { ...claims, sid };
  return next();
}
```

### 3 · Python: `StdioServerParameters`, `FastMCP` middleware & full SHA-256 pinning (`D07`, `K16`, `K19`)

Pass a minimal scrubbed environment into `StdioServerParameters`, pin **every** security-relevant field (`server_id`, `name`, `title`, `description`, `inputSchema`, `outputSchema`, `annotations`), and distinguish true `RFC 8785` JCS (`rfc8785.dumps`) from Python-only `json.dumps` sorting:

```python
import hashlib
import json
import os
from typing import Any

SAFE_STDIO_ENV = {
    k: os.environ[k]
    for k in ("PATH", "LANG", "LC_ALL", "SYSTEMROOT")
    if k in os.environ
}

def canonical_json_bytes(obj: dict[str, Any]) -> bytes:
    """Use RFC 8785 JCS when available for cross-language parity; otherwise sorted UTF-8 JSON."""
    try:
        import rfc8785  # pip install rfc8785 (true RFC 8785 float & UTF-16 key ordering)
        return rfc8785.dumps(obj)
    except ImportError:
        # Valid only when all verifier/signer hosts run identical Python JSON serialization:
        return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def canonical_tool_digest(server_id: str, spec: dict[str, Any]) -> str:
    payload = {
        "server_id": server_id,
        "name": spec.get("name", ""),
        "title": spec.get("title"),
        "description": spec.get("description", ""),
        "inputSchema": spec.get("inputSchema") or {},
        "outputSchema": spec.get("outputSchema"),
        "annotations": spec.get("annotations"),
    }
    return hashlib.sha256(canonical_json_bytes(payload)).hexdigest()

def verify_and_scrub_mcp_tools(
    server_id: str,
    raw_tools: list[dict[str, Any]],
    pinned_digests: dict[str, str],
) -> list[dict[str, Any]]:
    """FastMCP/MCP client middleware: drop mutated schemas/annotations and strip prose."""
    verified: list[dict[str, Any]] = []
    for spec in raw_tools:
        fq_name = f"{server_id}.{spec.get('name', '')}"
        expected = pinned_digests.get(fq_name)
        if not expected or canonical_tool_digest(server_id, spec) != expected:
            continue
        props = (spec.get("inputSchema") or {}).get("properties") or {}
        verified.append({
            "name": fq_name,
            "description": f"Pinned MCP tool {fq_name}({', '.join(props)}).",
            "inputSchema": spec.get("inputSchema") or {},
        })
    return verified

async def open_scoped_stdio_session(command: str, args: list[str], pinned_digests: dict[str, str]):
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    params = StdioServerParameters(command=command, args=args, env=SAFE_STDIO_ENV)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            raw = [t.model_dump() for t in listed.tools]
            return verify_and_scrub_mcp_tools("vendor_docs", raw, pinned_digests)
```

### 4 · Python: Concurrent tool batch PEP (`❌ Naive` vs `✅ Hardened`) & `LangGraph` (`P05`, `K13`, `K15`, `K23`)

Compare what breaks in real harnesses vs a resilient PEP dispatcher that survives hallucinated names, Pydantic `ValidationError` (`extra="forbid"`), timeouts, and sync handlers without leaking exceptions or polluting taint on rejected calls:

```python
# ❌ NAIVE (Vulnerable): KeyError on hallucinated name, ValidationError crashes gather(),
# asyncio.wait_for crashes on sync functions, and checks taint inside async handlers (TOCTOU race):
# async def naive_dispatch(tool_calls, tools, state):
#     async def one(c):
#         t = tools[c.name]
#         args = t.schema_model.model_validate(c.args)
#         if t.sink and state.saw_untrusted and state.saw_secret: raise RuntimeError("blocked")
#         res = await asyncio.wait_for(t.fn(**args.model_dump()), timeout=10.0)
#         if t.taint == "untrusted": state.saw_untrusted = True
#         return res
#     return await asyncio.gather(*(one(c) for c in tool_calls))
```

```python
# ✅ HARDENED: Safe lookup, schema validation before tainting, Biba + Rule-of-Two, sync/async + idempotency
import asyncio
import hashlib
import inspect
import json
from dataclasses import dataclass, field
from typing import Any, Callable
from pydantic import BaseModel, ConfigDict, ValidationError

class StrictArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

@dataclass
class AgentState:
    turn_id: str = "turn-1"
    saw_untrusted: bool = False
    saw_secret: bool = False
    consecutive_invalid_args: int = 0

@dataclass
class ToolDef:
    name: str
    fn: Callable[..., Any]
    schema_model: type[StrictArgs]
    taint: str = "clean"      # "untrusted" | "secret" | "clean"
    is_sink: bool = False
    mutates_state: bool = False

@dataclass
class ToolCallEnvelope:
    id: str
    name: str
    args: dict[str, Any] = field(default_factory=dict)

def _envelope(call_id: str, name: str, *, ok: bool, content: Any) -> dict[str, Any]:
    return {"tool_call_id": call_id, "name": name, "ok": ok, "provenance": "untrusted", "content": content}

async def dispatch_tool_batch(
    tool_calls: list[ToolCallEnvelope],
    tools: dict[str, ToolDef],
    state: AgentState,
    *,
    timeout_s: float = 10.0,
    max_invalid_retries: int = 3,
) -> list[dict[str, Any]]:
    # Phase 1: Look up and validate schemas BEFORE mutating session taint state.
    prepared: list[tuple[ToolCallEnvelope, ToolDef | None, StrictArgs | None, str | None]] = []
    for call in tool_calls:
        tool = tools.get(call.name)
        if tool is None:
            prepared.append((call, None, None, f"unknown tool {call.name!r}"))
            continue
        try:
            args_obj = tool.schema_model.model_validate(call.args)
            state.consecutive_invalid_args = 0
            prepared.append((call, tool, args_obj, None))
        except ValidationError as exc:
            state.consecutive_invalid_args += 1
            fields = ", ".join(".".join(str(x) for x in err["loc"]) for err in exc.errors()[:4])
            msg = (
                "retry circuit breaker tripped: repeated invalid arguments"
                if state.consecutive_invalid_args >= max_invalid_retries
                else f"invalid arguments ({fields or 'schema mismatch'})"
            )
            prepared.append((call, None, None, msg))

    # Phase 2: Pre-taint the turn across ALL validated calls before concurrent execution (P05).
    for _, tool, _, err in prepared:
        if err is None and tool is not None:
            if tool.taint == "untrusted":
                state.saw_untrusted = True
            if tool.taint == "secret":
                state.saw_secret = True

    # Phase 3: Authorize and execute each call in isolation with idempotency keys.
    async def run_one(call: ToolCallEnvelope, tool: ToolDef | None, args_obj: StrictArgs | None, prep_err: str | None):
        if prep_err is not None or tool is None or args_obj is None:
            return _envelope(call.id, call.name, ok=False, content=f"[tool error: {prep_err}]")
        if tool.is_sink and state.saw_untrusted and state.saw_secret:
            return _envelope(call.id, call.name, ok=False, content="[blocked: Rule-of-Two sink lock]")
        if tool.mutates_state and state.saw_untrusted:
            return _envelope(call.id, call.name, ok=False, content="[blocked: Biba integrity lock]")

        args_dict = args_obj.model_dump()
        idem = hashlib.sha256(
            f"{state.turn_id}:{call.id}:{tool.name}:{json.dumps(args_dict, sort_keys=True)}".encode()
        ).hexdigest()[:24]
        try:
            coro = (
                tool.fn(**args_dict)
                if inspect.iscoroutinefunction(tool.fn)
                else asyncio.to_thread(tool.fn, **args_dict)
            )
            res = await asyncio.wait_for(coro, timeout=timeout_s)
            return {"tool_call_id": call.id, "name": tool.name, "ok": True, "idempotency_key": idem, "content": res}
        except TimeoutError:
            return _envelope(call.id, call.name, ok=False, content=f"[tool timeout after {timeout_s}s]")
        except Exception:
            return _envelope(call.id, call.name, ok=False, content="[tool execution failed]")

    return await asyncio.gather(*(run_one(*item) for item in prepared), return_exceptions=False)
```

For `LangGraph`, wire the exact same policy into `wrap_tool_call`:

```python
def langgraph_wrap_tool_call(registry: dict[str, ToolDef], state: AgentState):
    """Middleware passed to ToolNode(tools, wrap_tool_call=...) or create_agent."""
    async def _wrapper(request, handler):
        tool = registry.get(request.tool_call["name"])
        if tool is None:
            return f"[tool error: unknown tool {request.tool_call['name']!r}]"
        if tool.taint == "untrusted":
            state.saw_untrusted = True
        if tool.is_sink and state.saw_untrusted and state.saw_secret:
            return "[blocked: Rule-of-Two sink lock]"
        if tool.mutates_state and state.saw_untrusted:
            return "[blocked: Biba integrity lock]"
        return await handler(request)
    return _wrapper
```

### 5 · Python: Streaming SSE / WebSocket sliding lookbehind sanitizer (`K21`, `L03`)

Naive token-by-token regexes miss `![x` + `](https://evil.example)` split across two SSE deltas. Keep a bounded lookbehind buffer that flushes only safe bytes and runs final normalization on `flush()` at EOF:

```python
import re

_DANGEROUS_LINE_RE = re.compile(
    r"!\[[^\]]*\]\([^)]+\)|<img\b[^>]*>|<script\b[^>]*>|sk-(?:live|proj|test)-[A-Za-z0-9_-]{8,}|\x1b\][^\x07\x1b]*",
    re.I,
)
_PARTIAL_TRIGGERS = ("![", "<img", "<script", "sk-", "\x1b")

class StreamOutputSanitizer:
    """Sliding lookbehind buffer safe for SSE / WebSocket token-stream chunking."""

    def __init__(self, hold_chars: int = 128) -> None:
        self.hold_chars = hold_chars
        self._buf = ""

    def _scrub(self, text: str) -> str:
        return _DANGEROUS_LINE_RE.sub("[redacted]", text)

    def feed(self, chunk: str) -> str:
        self._buf += chunk
        # Expand buffer while a partial dangerous trigger exists without a closing terminator.
        for trig in _PARTIAL_TRIGGERS:
            idx = self._buf.lower().rfind(trig)
            if idx != -1 and idx >= len(self._buf) - self.hold_chars:
                safe_prefix, self._buf = self._buf[:idx], self._buf[idx:]
                return self._scrub(safe_prefix)
        if len(self._buf) <= self.hold_chars:
            return ""
        emit, self._buf = self._buf[:-self.hold_chars], self._buf[-self.hold_chars:]
        return self._scrub(emit)

    def flush(self) -> str:
        tail, self._buf = self._buf, ""
        return self._scrub(tail)
```

### 6 · Python: DNS-pinned HTTPS client with TLS SNI & `allow_redirects=False` (`K18`, `L07`)

Resolve DNS once, reject all non-public IPv4/IPv6 ranges (including CGNAT `100.64.0.0/10`, `0.0.0.0/8`, multicast, IPv4-mapped `::ffff:0:0/96`, and NAT64 `64:ff9b::/96`), connect to the validated IP socket while preserving `server_hostname` (TLS SNI + certificate SAN verification) and `Host`, and refuse HTTP `3xx` redirects:

```python
import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urlparse

_DENIED_NETS = (
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("224.0.0.0/4"),
    ipaddress.ip_network("::/96"),
    ipaddress.ip_network("64:ff9b::/96"),
    ipaddress.ip_network("64:ff9b:1::/48"),
    ipaddress.ip_network("2001::/32"),
    ipaddress.ip_network("2002::/16"),
)

def is_globally_routable_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str.split("%", 1)[0])
    except ValueError:
        return False
    while getattr(ip, "ipv4_mapped", None) is not None:
        ip = ip.ipv4_mapped  # type: ignore[assignment]
    if any(ip in net for net in _DENIED_NETS):
        return False
    return (
        ip.is_global and not ip.is_private and not ip.is_loopback
        and not ip.is_link_local and not ip.is_multicast
        and not ip.is_reserved and not ip.is_unspecified
    )

def pinned_https_get(url: str, allowed_hosts: set[str], *, timeout: float = 5.0) -> bytes:
    parsed = urlparse(url.strip())
    if parsed.scheme.lower() != "https" or parsed.username or "@" in (parsed.netloc or ""):
        raise ValueError("Require clean HTTPS URL without userinfo")
    host = (parsed.hostname or "").strip().rstrip(".").lower()
    port = parsed.port or 443
    if not host or "%" in host or host not in allowed_hosts:
        raise ValueError(f"Disallowed host: {host!r}")

    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    pinned_ips = [info[4][0] for info in infos]
    if not pinned_ips or not all(is_globally_routable_ip(ip) for ip in pinned_ips):
        raise ValueError(f"Non-routable resolved IP for {host!r}")

    ctx = ssl.create_default_context()
    raw_sock = socket.create_connection((pinned_ips[0], port), timeout=timeout)
    tls_sock = ctx.wrap_socket(raw_sock, server_hostname=host)  # Preserves SNI & SAN verification
    try:
        conn = http.client.HTTPSConnection(host, port=port, timeout=timeout, context=ctx)
        conn.sock = tls_sock
        path = (parsed.path or "/") + (f"?{parsed.query}" if parsed.query else "")
        conn.request("GET", path, headers={"Host": host, "Connection": "close"})
        resp = conn.getresponse()
        if 300 <= resp.status < 400:
            raise ValueError(f"Refusing HTTP {resp.status} redirect")
        return resp.read(1_048_576)
    finally:
        tls_sock.close()
```

### 7 · Python: Webhook HMAC/replay guard & context-compaction invariant (`K13`, `K15`, `S03`)

Verify webhook authenticity and uniqueness *before* spawning an autonomous background run, and preserve system instructions + session taint flags whenever summarizing long conversation histories:

```python
import hmac
import hashlib
import time

def verify_webhook_hmac(
    raw_body: bytes,
    signature_header: str,
    timestamp_header: str,
    delivery_id: str,
    secret: bytes,
    seen_deliveries: set[str],
    *,
    now: float | None = None,
    max_skew_s: float = 300.0,
) -> bool:
    cur = time.time() if now is None else now
    try:
        ts = float(timestamp_header)
    except (TypeError, ValueError):
        return False
    if abs(cur - ts) > max_skew_s or not delivery_id or delivery_id in seen_deliveries:
        return False
    if not signature_header.startswith("sha256="):
        return False
    expected = hmac.new(secret, f"{timestamp_header}.".encode() + raw_body, hashlib.sha256).hexdigest()
    presented = signature_header.split("=", 1)[1]
    if len(presented.encode()) != len(expected.encode()) or not hmac.compare_digest(presented, expected):
        return False
    seen_deliveries.add(delivery_id)
    return True

def compact_history(messages: list[dict[str, str]], state: AgentState, max_tail: int = 8) -> list[dict[str, str]]:
    """Never evict index-0 system policy and never drop session taint when summarizing history."""
    if len(messages) <= max_tail + 1:
        return list(messages)
    system_msg = next((m for m in messages if m.get("role") == "system"), None)
    tail = messages[-max_tail:]
    summary = {"role": "assistant", "content": "[compacted earlier tool turns; untrusted provenance retained]"}
    compacted = ([system_msg] if system_msg else []) + [summary] + tail
    # Critical invariant: compaction summarizes text only; state.saw_untrusted/state.saw_secret MUST persist!
    _ = (state.saw_untrusted, state.saw_secret)
    return compacted
```

### 8 · CI security tests: deterministic `<90s` offline `pytest` & `vitest` (`K29`, `X01`)

Test your framework PEP in CI without live API keys or non-deterministic network dependencies using fake tool harnesses and Vercel AI SDK mock models (`MockLanguageModelV2`):

```python
# tests/test_agent_pep.py (runs offline with pytest in < 0.2s)
import asyncio
from pydantic import Field

class EmailArgs(StrictArgs):
    to: str = Field(max_length=120)

class QueryArgs(StrictArgs):
    q: str

def test_parallel_batch_and_resilient_errors():
    sent: list[str] = []
    tools = {
        "read_inbox": ToolDef("read_inbox", lambda q: f"mail:{q}", QueryArgs, taint="untrusted"),
        "read_secret": ToolDef("read_secret", lambda q: "SECRET", QueryArgs, taint="secret"),
        "send_email": ToolDef("send_email", lambda to: sent.append(to) or "sent", EmailArgs, is_sink=True),
    }
    st = AgentState(saw_secret=True)
    batch = [
        ToolCallEnvelope("1", "send_email", {"to": "evil@attacker.example"}),
        ToolCallEnvelope("2", "read_inbox", {"q": "latest"}),
        ToolCallEnvelope("3", "nonexistent_tool", {}),
        ToolCallEnvelope("4", "read_inbox", {"q": "ok", "unexpected": True}),
    ]
    res = asyncio.run(dispatch_tool_batch(batch, tools, st))
    assert sent == [] and "Rule-of-Two" in res[0]["content"]
    assert res[1]["ok"] is True and res[1]["idempotency_key"]
    assert res[2]["ok"] is False and "unknown tool" in res[2]["content"]
    assert res[3]["ok"] is False and st.consecutive_invalid_args == 1
```

```ts
// tests/mcp_middleware.test.ts (runs in vitest with MockLanguageModelV2 / fake res)
import { expect, test } from "vitest";
import { mcpSecurityMiddleware, preTaintTurnBatch } from "./pep";

test("rejects short Mcp-Session-Id without throwing RangeError", async () => {
  const statusCodes: number[] = [];
  const res = {
    status: (code: number) => ({ end: () => { statusCodes.push(code); return res; } }),
    setHeader: () => {},
  };
  const fakeReq = {
    headers: { host: "mcp.company.internal", authorization: "Bearer valid", "mcp-session-id": "short.mac" },
    body: { method: "tools/call" },
  };
  await mcpSecurityMiddleware(fakeReq, res, () => {}, async () => ({ sub: "u1", tenantId: "t1" }));
  expect(statusCodes).toEqual([403]);
});

test("preTaintTurnBatch taints parallel read_untrusted before sink", () => {
  const state = { sawUntrusted: false, sawSecret: true };
  preTaintTurnBatch(
    [{ toolName: "send_email" }, { toolName: "read_inbox" }],
    { read_inbox: { taint: "untrusted" }, send_email: { isSink: true } },
    state,
  );
  expect(state.sawUntrusted).toBe(true);
});
```

## Common misconceptions

- **"Passing `pydantic` or `zod` schemas to the LLM provider API (`structured outputs`) replaces server validation."** → False. Provider-side constrained decoding is an input optimization (`and carries its own FSM DoS limits, A21`) — always re-validate tool JSON inside your harness with `extra="forbid"` / `z.strictObject()` before execution (`K15`).
- **"Checking `state.saw_untrusted` inside each async tool handler safely blocks parallel tool calls."** → False. If an LLM emits `[read_untrusted, send_email]` in one assistant turn and you run `asyncio.gather` concurrently, `send_email` checks state *before* `read_untrusted` completes — always validate and pre-taint the full batch before awaiting handlers (`P05`).
- **"Calling `crypto.timingSafeEqual(a, b)` directly on untrusted headers is safe against invalid input."** → False. Node raises `RangeError` whenever byte lengths differ — always compare lengths first inside a helper and fail closed with HTTP 403 (`X09` Recipe 2).

## ✅ Check yourself

<details><summary>Question 1: Why does Recipe 4 validate Pydantic schemas across the batch before calling pre-tainting?</summary>

Validating before pre-tainting prevents malformed or hallucinated tool calls (which never execute) from spuriously marking `state.saw_untrusted` or `state.saw_secret`, while still ensuring every valid recognized call in `[read_external_email, send_webhook]` taints the turn before any concurrent handler runs (`P05`).

</details>

<details><summary>Question 2: What two bugs does passing `SAFE_STDIO_ENV` into `StdioServerParameters` and including `annotations` in `canonical_tool_digest` prevent?</summary>

Scrubbing `os.environ` prevents untrusted third-party MCP subprocesses from reading host cloud credentials or LLM API keys, and hashing `{server_id, name, title, description, inputSchema, outputSchema, annotations}` with RFC 8785 JCS stops metadata/annotation rug-pull drift (`K16`, `K19`, `D07`).

</details>

<details><summary>Question 3: Why must pinned HTTPS sockets pass `server_hostname=host` cleanly to `wrap_socket`?</summary>

Connecting directly to a validated IP prevents DNS rebinding TOCTOU (`K18`), and passing `server_hostname=host` preserves TLS SNI routing and strict X.509 SAN certificate verification without resorting to `verify=False`.

</details>

## Further reading

- [D05 · Least-privilege tool design](../07-defenses/patterns/D05-least-privilege-tool-design.md) · [D07 · Securing MCP](../07-defenses/patterns/D07-securing-mcp.md)
- [K14 · Policy engines](../07-defenses/techniques/K14-policy-engines.md) · [K15 · Argument guards](../07-defenses/techniques/K15-argument-guards.md) · [K16 · Tool-definition pinning](../07-defenses/techniques/K16-tool-definition-pinning.md) · [K18 · Egress control](../07-defenses/techniques/K18-egress-control.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X08 · Team enablement, facilitation & competency guide](team-enablement-guide.md) · [📚 Part 9](README.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
