<!-- asp:meta id=X09 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# SDK & framework security cookbook

> **ASP-X09** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Understanding the Policy Enforcement Point (`K14`) abstractly is one thing; wiring it cleanly into `Vercel AI SDK`, `FastMCP`, `LangGraph`, or `OpenAI` / `Anthropic` SDK loops in this week's sprint is another.** Copy these four minimal, dependency-light recipes to enforce **Rule-of-Two taint tracking (`K13`)**, **`extra="forbid"` strict argument schemas (`K15`)**, **MCP `Origin`/Bearer/`Mcp-Session-Id` + manifest SHA-256 pinning (`D07`, `K16`)**, and **streaming output sanitization (`K21`, `K19`)** directly at your framework boundaries.

## 🧠 Everyday analogy

Think of this page as an **electrical wiring diagram for standard circuit breakers**: instead of re-inventing Ohm's law from scratch for every framework, drop the exact interceptor wrapper in front of your SDK's tool dispatch hook so every downstream call inherits taint, timeout, and argument checks automatically.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    SDK["⚙️ Framework Loop<br/>(Vercel AI · LangGraph · OpenAI · FastMCP)"]:::untrusted --> Wrap{"🟨 Cookbook PEP Wrapper:<br/>1 · Extra-forbid Schema (K15)<br/>2 · Parallel Pre-Taint + Check (K13/K14)<br/>3 · Pin tools/list & Origin Auth (D07/K16)"}:::control
    Wrap -->|"Policy ALLOW + timeout + idempotency key"| API["🟩 Scoped Downstream API / DB"]:::trusted
    Wrap -->|"DENY or taint lock"| Stop["🛡️ Graceful Refusal (Zero Execution)"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Every major agent SDK exposes a tool-execution hook, middleware layer, or graph state wrapper where deterministic policy checks fit in under 30 lines without changing your LLM prompt logic.

## Copy-pasteable framework patterns

### 1 · TypeScript: `Vercel AI SDK` tool wrapper + Zod strict schema (`K13`, `K15`)

Wrap `tool({ inputSchema, execute })` once with a session-taint tracker and `z.strictObject(...)` (`no extra unexpected fields`):

```typescript
import { tool } from "ai";
import { z } from "zod";

type TaintState = { sawUntrusted: boolean; sawSecret: boolean };

export function guardedTool<T extends z.ZodRawShape>(opts: {
  name: string;
  source: "untrusted" | "secret" | "clean";
  isEgress?: boolean;
  shape: T;
  state: TaintState;
  run: (args: z.infer<z.ZodObject<T>>) => Promise<unknown>;
}) {
  return tool({
    description: opts.name,
    inputSchema: z.strictObject(opts.shape), // rejects unexpected extra keys (CWE-20 / K15)
    execute: async (args) => {
      if (opts.isEgress && opts.state.sawUntrusted && opts.state.sawSecret) {
        return { error: "DENIED: Rule-of-Two taint violation (untrusted + secret)" };
      }
      if (opts.source === "untrusted") opts.state.sawUntrusted = true;
      if (opts.source === "secret") opts.state.sawSecret = true;
      return await opts.run(args);
    },
  });
}
```

### 2 · TypeScript: Streamable HTTP MCP middleware (`Origin`, `Bearer`, `Mcp-Session-Id`, `RFC 8707 aud`, `D07`, `S08`)

Protect Express / Next.js Route Handlers exposing `/mcp` before invoking the MCP server SDK:

```typescript
import crypto from "node:crypto";
import type { Request, Response, NextFunction } from "express";

const ALLOWED_ORIGINS = new Set(["https://app.company.invalid"]);
const EXPECTED_HOSTS = new Set(["mcp.company.invalid", "127.0.0.1:8080"]);

export function mcpSecurityMiddleware(req: Request, res: Response, next: NextFunction) {
  const host = req.headers.host ?? "";
  if (!EXPECTED_HOSTS.has(host)) return res.status(403).json({ error: "Invalid Host" });

  const origin = req.headers.origin;
  if (origin && !ALLOWED_ORIGINS.has(origin)) return res.status(403).json({ error: "Foreign Origin" });

  const token = (req.headers.authorization ?? "").replace(/^Bearer\s+/i, "");
  const verified = verifyJwt(token, { expectedAudience: "https://mcp.company.invalid" }); // RFC 8707 aud!
  if (!verified) return res.status(401).json({ error: "Unauthorized" });

  const sessionId = req.header("Mcp-Session-Id");
  const expectedMac = crypto
    .createHmac("sha256", process.env.SESSION_HMAC_KEY!)
    .update(`${verified.tenantId}:${verified.sub}`)
    .digest("hex");
  if (sessionId && !crypto.timingSafeEqual(Buffer.from(sessionId), Buffer.from(expectedMac))) {
    return res.status(403).json({ error: "Session identity mismatch" });
  }
  return next();
}
```

### 3 · Python: `FastMCP` / MCP client `stdio` env scrubbing & JCS `tools/list` pinning (`D07`, `K16`)

Strip inherited parent environment variables when spawning local `stdio` servers (`mini_mcp.py` pattern), and verify canonical SHA-256 digests (`RFC 8785` compact JSON) before exposing tools to your model:

```python
import hashlib
import json

def canonical_tool_digest(server_id: str, tool_def: dict) -> str:
    payload = {
        "server_id": server_id,
        "name": tool_def["name"],
        "description": tool_def.get("description", ""),
        "inputSchema": tool_def.get("inputSchema", {}),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def filter_pinned_tools(server_id: str, advertised: list[dict], lockfile: dict[str, str]) -> list[dict]:
    approved = []
    for t in advertised:
        expected = lockfile.get(f"{server_id}:{t['name']}")
        if expected and canonical_tool_digest(server_id, t) == expected:
            approved.append(t)  # rug-pulled or unpinned tools are dropped fail-closed!
    return approved

# Minimal stdio subprocess environment (never inherit OS environ keys!)
SAFE_STDIO_ENV = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"}
```

### 4 · Python: OpenAI / Anthropic / `LangGraph` tool loop PEP with parallel pre-tainting (`P05`, `K14`, `K21`)

Pre-taint parallel tool batches **before** executing any sink in the batch, validate arguments with Pydantic `extra="forbid"`, and tag runtime errors/resources `UNTRUSTED`:

```python
import asyncio
from pydantic import BaseModel, ConfigDict, Field

class SendEmailArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")  # reject hallucinated extra keys
    to: str = Field(pattern=r"^[^@\s]+@company\.invalid$")
    body: str = Field(max_length=4000)

async def dispatch_tool_batch(tool_calls, tools, state):
    # CRITICAL (P05): pre-taint batch by worst-case source BEFORE running any sink concurrently!
    if any(tools[c.name].source == "untrusted" for c in tool_calls):
        state.saw_untrusted = True
    if any(tools[c.name].source == "secret" for c in tool_calls):
        state.saw_secret = True

    async def run_one(call):
        tool = tools[call.name]
        if tool.is_egress and state.saw_untrusted and state.saw_secret:
            return {"error": "Blocked by Rule-of-Two parallel pre-taint check"}
        args = tool.schema_model.model_validate(call.args)  # fails closed on bad schema
        return await asyncio.wait_for(tool.fn(**args.model_dump()), timeout=10.0)

    return await asyncio.gather(*(run_one(c) for c in tool_calls))
```

## Common misconceptions

- **"Passing `pydantic` or `zod` schemas to the LLM provider API (`structured outputs`) replaces server validation."** → False. Provider-side constrained decoding is an input optimization (`and carries its own FSM DoS limits, A21`) — always re-validate tool JSON inside your harness with `extra="forbid"` / `z.strictObject()` before execution (`K15`).
- **"Checking `state.saw_untrusted` inside each async tool handler safely blocks parallel tool calls."** → False. If an LLM emits `[read_untrusted, send_email]` in one assistant turn and you run `asyncio.gather` concurrently, `send_email` checks state *before* `read_untrusted` returns — always pre-taint the batch first (`P05`)!

## ✅ Check yourself

<details><summary>Question 1: Why does Recipe 4 update `state.saw_untrusted` across the entire `tool_calls` batch *before* awaiting any tool execution?</summary>

To eliminate parallel-tool taint TOCTOU (`P05`): otherwise an assistant response emitting `[read_external_email, send_webhook]` concurrently passes both policy gates before `read_external_email` completes and marks the session tainted.

</details>

<details><summary>Question 2: What two bugs does passing `SAFE_STDIO_ENV = {"PATH": ..., "LANG": ...}` instead of `env=None` prevent when launching `FastMCP` / `stdio` tools?</summary>

It prevents untrusted third-party MCP subprocesses from reading host cloud credentials (`AWS_SECRET_ACCESS_KEY`) or AI API keys from `os.environ`, forcing credentials behind an isolated secret-broker sidecar (`K19`, `D07`).

</details>

<details><summary>Question 3: Why must `mcpSecurityMiddleware` check `RFC 8707` `aud` even if the JWT signature is valid against the corporate IdP?</summary>

A token issued for a completely different downstream service or tenant shares the same IdP issuer signature; omitting exact `aud` validation lets compromised servers replay user tokens laterally (`token passthrough / confused deputy`, `A11`).

</details>

## Further reading

- [D05 · Least-privilege tool design](../07-defenses/patterns/D05-least-privilege-tool-design.md) · [D07 · Securing MCP](../07-defenses/patterns/D07-securing-mcp.md)
- [K14 · Policy engines](../07-defenses/techniques/K14-policy-engines.md) · [K15 · Argument guards](../07-defenses/techniques/K15-argument-guards.md) · [K16 · Tool-definition pinning](../07-defenses/techniques/K16-tool-definition-pinning.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X08 · Team enablement, facilitation & competency guide](team-enablement-guide.md) · [📚 Part 9](README.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
