<!-- asp:meta id=P05 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Tool calling & the agent loop

> **ASP-P05** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

An LLM cannot execute code or touch files itself; **tool calling** lets the model emit structured JSON asking a host application (the **harness**) to run a function and feed the text output back into the model's context. Putting that cycle in a `while` loop turns a passive text generator into an **agent** — and places the **only deterministic enforcement point** inside the harness, *between* the model's request and tool execution.

## 🧠 Everyday analogy

Think of the LLM as a navigator locked inside a submarine who can only talk over an intercom, and the **harness** as the crew member holding the levers. Every time the navigator says "Pull the periscope lever", the crew can check a rulebook before pulling it — or blindly obey whatever the navigator shouts.

## The picture

```mermaid
sequenceDiagram
    autonumber
    actor User as 🟩 User
    participant Harness as 🟨 Harness + Policy Gate
    participant LLM as 🧠 Model (stateless)
    participant Tool as 🔧 Tool / External Data

    User->>Harness: "Summarize my latest email"
    Harness->>LLM: System prompt + tool schemas + user task
    LLM-->>Harness: tool_call: read_email(id="latest")
    Note over Harness: Deterministic check BEFORE execution
    Harness->>Tool: Execute read_email(id="latest")
    Tool-->>Harness: 🟥 Email body (may contain injection)
    Harness->>LLM: Append tool result into shared context
    LLM-->>Harness: Next decision: tool_call OR final answer
    Harness-->>User: Rendered response
```

Every tool call and every tool result passes through the harness, making the harness — not the model — the sole place where hard security checks can live.

## How it works

### 1 · What "tool calling" actually is

1. At startup, the harness sends **tool schemas** (name, natural-language description, JSON parameter schema) inside the model's prompt context.
2. Instead of generating plain prose, the model predicts a structured `tool_call` object (`{"name": "read_file", "arguments": {"path": "README.md"}}`).
3. **Crucial insight:** The model does not execute `read_file`. The host harness receives that JSON, optionally runs validation or policy checks, invokes the real function, and appends the returned text back into the conversation as a `tool` message.

### 2 · The ReAct (Reason + Act) loop

Agents repeat `observe → reason → emit tool_call → execute → append tool result` until the model stops requesting tools or hits a maximum step count. Because **step `N+1` reads the raw tool output from step `N`**, any untrusted text returned by a tool immediately becomes part of the prompt steering the next decision.

### 3 · Spectrum of autonomy

| Level | Description | Example | Risk profile |
|---|---|---|---|
| **Single-turn assistant** | User approves or triggers each tool manually | "Draft this reply" | Low blast radius |
| **Interactive agent** | Multi-step loop with approval prompts on sensitive tools | IDE coding assistant | Approval fatigue (`F21`), config tampering (`A10`) |
| **Autonomous / background agent** | Runs on webhooks, emails, or CRON with no human present | Support triage bot, CI PR bot | Silent exfiltration (`B01`, `B04`), runaway loops (`A21`) |

### 4 · Where security must sit

Because the harness parses every `tool_call` before execution and inspects every `tool_result` before feeding it back to the LLM, the harness is the **Reference Monitor** ([F11](../01-security-fundamentals/F11-reference-monitors-toctou.md)). Everything inside `labs/labkit/` works this exact way (`Agent` calls `Policy.check(call, tool, state)` before running any tool).

### 5 · Parallel tools, timeouts, and production traps *(overview)*

Notice one core `101` intuition before building deeper: modern agents can emit several tool calls in one reply, and external tools can hang or retry over unstable networks (`SSE` streaming / `WebSockets`). Every deterministic permission decision (**`PDP`** — the outer rule engine checking allowed actions) and **Content Security Policy (`CSP`)** browser rule must run *around* the model loop, never inside it.

<details><summary><b>🟡 201 Go deeper: Async <code>asyncio.gather</code>, parallel-tool taint TOCTOU, PDP fail-closed modes & streaming buffers</b></summary>

Modern tool-calling models emit multiple `tool_calls` in a single assistant turn and production harnesses execute external APIs asynchronously (`asyncio.gather`). That creates four engineering traps if your harness assumes single-threaded sequential loops:

> [!WARNING]
> **Never evaluate parallel tool calls before updating session taint.** If `[read_external_email, send_webhook]` are policy-checked concurrently before `state.record()` marks the turn tainted, the sink escapes enforcement (**parallel-tool taint `TOCTOU`** — *Time-of-Check to Time-of-Use race*, `F11`).

- **Parallel-tool taint `TOCTOU` mitigation:** Either evaluate and execute tool batches **sequentially** one call at a time, or **pre-taint the entire batch** using worst-case `tool.source` labels before dispatching any `sink` (`K14`).
- **Per-tool wall-clock timeouts & bounded retries:** Wrap every tool handler (`asyncio.wait_for`) so a hanging upstream server cannot exhaust worker pools (`A21`).
- **Deterministic idempotency keys:** Attach a **harness-owned idempotency key** (`hash(session_id, step_id, canonical_args)`) to mutating downstream API calls so model retries after network timeouts never double-charge refunds or duplicate emails (`S05`).
- **Fail-closed Policy Decision Point (`PDP`) & taint stores:** If Redis/Valkey taint state or the `PDP` times out, fail closed for privileged or external-sink actions (allow only zero-mutation / read-only fallback if explicitly defined, `K14`).
- **Streaming output sanitization (`SSE` Server-Sent Events / `WebSockets`):** Never validate tokens per chunk or buffer an entire response; use a server-side **sliding lookbehind buffer** (`holding partial [, <, sk-, or ESC sequences`) paired with strict client `CSP` (*Content Security Policy*) + AST rendering ([K21](../07-defenses/techniques/K21-safe-rendering.md), [K19](../07-defenses/techniques/K19-secret-brokering.md)).

</details>

## 🔁 Classic analog · 🤖 Why this loop matters for security

In web applications, the browser is untrusted client code; the **backend server** enforces authorization before writing to a database. In an agent, the **LLM is the untrusted planner**, and the **harness / policy gate is the backend server** enforcing what tools, arguments, and data flows are permitted.

## Common misconceptions

- **Misconception:** "Tools run inside the AI provider's cloud, so we don't control them." **Correction:** Except for vendor-hosted tools, *your* application harness executes local/MCP tools and decides what data enters the prompt and which tool calls are executed.
- **Misconception:** "Tool descriptions are just documentation for humans." **Correction:** Tool descriptions are injected straight into the LLM's system context every turn — making poisoned tool descriptions a direct attack vector ([B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md)).

## ✅ Check yourself

<details><summary>Question 1: Does the LLM execute Python functions or shell commands directly during tool calling?</summary>

No. The LLM only generates structured text requesting a tool name and arguments. The host harness validates and executes the function, then returns the output to the model.

</details>

<details><summary>Question 2: Why does an indirect prompt injection happen across loop iterations rather than only on turn 1?</summary>

Because the harness appends each tool's output back into the model's context window before asking for the next action, giving external data read in turn 1 control over which tools get called in turn 2.

</details>

<details><summary>Question 3: Where is the right place to block `send_email` after an agent reads untrusted web text?</summary>

Inside the harness's deterministic policy gate (tracking session state outside the context window), before `send_email` executes — as practiced in [Lab L04](../labs/L04-lethal-trifecta/README.md).

</details>

## Further reading

- [Lab L00 · Setup & tour](../labs/L00-setup/README.md) (see a live loop trace in 60 seconds)
- [P07 · The Model Context Protocol (MCP)](P07-model-context-protocol.md)
- [P11 · Trust boundaries in an AI system](P11-trust-boundaries-in-ai-systems.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P04 · Embeddings & retrieval-augmented generation (RAG)](P04-embeddings-and-rag.md) · [📚 Part 2](README.md) · [Next: P06 · Memory & state ➡](P06-memory-and-state.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
