<!-- asp:meta id=K23 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Rate limits, budgets & loop breakers

> **ASP-K23** · 🟡 201 · Family: availability · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Every agent turn and external API call has real dollar, latency, and quota cost (`A21`, `M04`).** When prompt injection triggers endless `"retry 50 times"`, two bots get stuck in polite loops, or a rogue MCP server fires `sampling/createMessage` callbacks (`Unit 42, Dec 2025`), an unbounded agent loop drains monthly API budgets inside valid calls. **Rate limits, cumulative dollar/token budgets, step ceilings, and duplicate-call circuit breakers** cap availability & billing blast radius deterministically outside the LLM (`Lab L19`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Call["🧠 Agent Proposes Tool / Turn"] --> Gate["🟨 Budget & Loop Breaker (L19):<br/>• Steps <= max_steps<br/>• Cost <= $session_cap<br/>• Per-tool count <= cap<br/>• Repeated (tool, args) <= threshold"]:::control
    Gate -->|"Within budget & making progress"| Exec["🟩 Execute Tool / Inference"]:::trusted
    Gate -->|"Cap exceeded OR spin loop detected"| Trip["🛑 Circuit Open: Fail Closed Cleanly"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

## How it works

1. **Cumulative session cost & token ceilings (`Lab L19`):** Price every LLM generation (`input + output + thinking tokens`) and metered tool (`e.g. expensive_analyze = $0.50`) in deterministic harness state. Terminate execution once cumulative spend hits a per-run budget (`$2.00` interactive, custom tier for batch).
2. **Total step cap + per-tool invocation cap:** Bound both overall ReAct hops (`max_steps <= 10`), reasoning-model thinking budgets (`A21`), and high-cost tool calls (`max calls per tool <= 3`) per user turn so poisoned errors (`"try again!"`) cannot cycle indefinitely (`L19`).
3. **Duplicate-call & invalid-argument circuit breakers (`K15`, `X09`):** Hash `(tool.name, canonical_args)` on every call and trip immediately on the **first duplicate repeat (`2nd identical call`)** without new parameters (`Lab L19`). Track consecutive Pydantic/schema **`ValidationError`** failures across retries too: return sanitized field hints (`never stack traces`) and halt the session once consecutive invalid calls hit `<= 3` (`X09`).
4. **Token-bucket rate limits & MCP sampling quotas (`D07`, `F03`):** Enforce per-user, per-tenant, and per-MCP-server RPM/TPM token buckets (`blocking sampling/createMessage resource theft`, `Unit 42`) alongside hard billing caps on provider accounts.
5. **Grammar-constrained decoding bounds (`xgrammar`, `Outlines`, `llguidance`, `A21`, `A06`):** Bound caller-supplied `response_format` `json_schema` depth, byte size, `$ref` recursion, enum cardinality, and regex states; enforce compile timeouts + pre-compiled schema caches; run FSM bitset compilation off the GPU scheduler thread; and keep post-generation validation + refusal checks intact (`constrained syntax never guarantees safety`).

### Distributed enforcement, LLM token reservation & stream cancellation

Single-process in-memory counters (`id(state)` in toy `L19`) break immediately across horizontal Kubernetes pods and long streaming turns:

- **Atomic distributed reservation (`Redis` / `Valkey`):** Reserve estimated `max_tokens` cost atomically per tenant/session before dispatching inference/tool calls; upon completion, multiply raw token counts (`gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, plus reasoning and cache-read token counts) against server-side model pricing tables (`K30`) to reconcile **`asp.session.usd_cost`** (`A21`).
- **Stream abort propagation (`HTTP` / `SSE` cancellation):** Propagate client disconnects, timeout triggers, and policy halts downstream to abort active `vLLM` / provider streaming requests — otherwise cancelled responses continue burning GPU decode cycles until `max_tokens`.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Runaway infinite tool loops (`Lab L19`), indirect injection denial-of-wallet (`A21`), multi-agent chatter storms (`ASI08`), and covert MCP `sampling` quota drain (`Unit 42`) | Authorized **single-turn** malicious actions (e.g. reading `secrets.env` once and emailing it -> stopped by `D04` / `K13` / `K19`, not loop caps) |
| High-speed model-extraction scraping floods (`M04`) when paired with per-tenant API rate limits | Coordinated distributed denial-of-wallet across thousands of distinct unpaid accounts unless paired with signup bot controls / prepaid limits |

## Costs & trade-offs

- **Legitimate deep research vs runaway protection:** Long coding/research workflows sometimes validly iterate `15–25` tool calls; avoid false aborts by **resetting per-tool budgets carefully across distinct non-duplicate queries** and letting humans raise the cap explicitly on long-running jobs (`D06`).

## Where it comes from

- **Classic origins:** Network rate limiters, circuit breakers (`Release It!`, `microservice resilience`), and OS CPU/memory `ulimit`s.
- **Agentic threat basis:** OWASP `LLM10:2025` (*Unbounded Consumption*), `ASI08` (*Cascading Failures*), and Palo Alto Unit 42 (*MCP Sampling resource theft*, Dec 2025).

## Related techniques

- [A21 · Unbounded consumption & denial of wallet](../../04-attack-classes/A21-unbounded-consumption/README.md) · [M04 · Model theft & extraction](../../05-classic-ml-attacks/M04-model-theft-extraction.md)
- **Break-and-Fix lab:** [L19 · Denial-of-wallet loop](../../labs/L19-denial-of-wallet/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K22 · Canonicalization & invisible-character stripping](K22-canonicalization.md) · [📚 Part 7B](README.md) · [Next: K24 · Canary tokens & honeytokens ➡](K24-canary-tokens.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
