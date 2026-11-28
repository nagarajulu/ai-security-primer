<!-- asp:meta id=K30 level=201 status=draft last_reviewed=2026-11 template=technique -->
# Agent observability & audit trails

> **ASP-K30** · 🟡 201 · Family: detection & response · Maturity: ✅ production · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

**Traditional API logs (`POST /api/chat 200 OK`) cannot answer the single question an incident responder asks after an AI breach: *"Why did the agent run `send_email` or `rm`, and which untrusted chunk convinced it?"*** **Agent observability & audit trails** wrap every LLM call, RAG chunk fetch, sub-agent handoff, policy denial, and external tool execution inside **correlated provenance traces (OpenTelemetry GenAI conventions)** — stored **outside the agent's writable sandbox (`append-only`)** with secrets scrubbed beforehand (`K19`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Session["🧠 Agent Turn (trace_id · user · act)"] --> Spans["🟨 Emits Linked Span Tree (OTel GenAI):<br/>• prompt_id + version<br/>• rag.chunk_ids + provenance tags<br/>• policy.decision (allow/deny + reason)<br/>• tool.name + redacted_args + token_cost"]:::control
    Spans --> Scrub["🟨 Pre-Log Secret Redactor (K19)<br/>(strips API keys/PII before disk)"]:::control
    Scrub --> Store["🟩 Append-Only Immutable SIEM / Log Store<br/>(unreachable by agent! D13 / L21)"]:::trusted
    Store --> Rules["🚨 SIEM Detections: Canary Hits +<br/>Untrusted -> Private -> Sink Transitions"]:::untrusted
```

Notice the golden rule shared with classic forensics (`F20`): **the agent running in the sandbox must NEVER hold write or delete access to its own audit logs (`append-only remote sink`).**

## How it works

1. **Correlate causality across whole trajectories (OpenTelemetry GenAI conventions):** Tag every session with a unified `trace_id`, caller `user_id` + delegated agent identity (`act`, `D10`), prompt/model version, and cumulative token/USD spend (`K23`). Child spans link **each retrieved document ID + provenance tier (`verified` vs `untrusted`, `K13`)** directly to downstream LLM generations and subsequent tool calls (`detecting B01 / B18 multi-hop causal paths`).
2. **Record *both* allowed and blocked policy decisions (`D13`, `Lab L21`):** Log every `Decision.deny(reason)` from `LabPolicy.check()`, `prepare_tools()`, and `filter_output()` with rule ID and target argument metadata — blocked probes reveal live attacker enumeration before a bypass lands (`F20`).
3. **Scrub credentials *before* emitting spans (`K19`, `D15`):** Never ship raw `.env` values, OAuth bearer strings, or unmasked customer PII straight into analytics ClickHouse/log indices (`DeepSeek / Moltbook lessons`, `A14`); hash/truncate high-sensitivity fields while preserving canary match markers (`K24`, `L21`).
4. **Ship high-signal detection views (`D13`, `Lab L21`):** Query structured audit trails for:
   - Canary token alerts (`raw`, `Base64`, `URL-encoded`, `CRITICAL`, `L21`).
   - Session taint chains transitioning `UNTRUSTED -> PRIVATE -> SINK`.
   - Unexpected MCP manifest hash mismatches (`K16`) or config-write denials (`L13`).

## What it stops — and what it doesn't

| Enables / Stops | Does not stop on its own |
|---|---|
| Fast **forensic root-cause analysis (`B06`, `Hugging Face >17k events` forensics)**, proving blast radius (which records were read?), catching active probing (`L21`), and tracking cost attribution (`K23`) | Proactive prevention **unless** tied to inline blocking (`K14`–`K20`), active canary blocking (`L21`), or SOC kill switches (`D13`) |
| Cross-agent attribution (`which user triggered which sub-agent handoff?`, `D10`) | Raw secret leaks inside logs themselves if pre-log redaction (`K19`) and DB auth (`A17`, `D15`) are omitted |

## Costs & trade-offs

- **Trace storage volume vs forensic completeness:** Logging full raw prompt texts for millions of turns inflates storage bills and privacy scope (`D15`). Store structural spans + doc IDs + SHA-256 hashes (and redacted summaries) by default, escalating full scrubbed payload capture dynamically on tainted/flagged sessions (`TTL <= 30 days`).

## Where it comes from

- **Open telemetry standards:** **OpenTelemetry GenAI Semantic Conventions** (`otel/semantic-conventions` for `gen_ai.*` spans/metrics) + classic security audit-logging principles (`Anderson 1972`, `F20`).

## Related techniques

- [F20 · Logging, detection & incident response](../../01-security-fundamentals/F20-logging-detection-ir.md) · [D13 · Detection & incident response](../operating/D13-detection-and-ir.md)
- [K24 · Canary tokens](K24-canary-tokens.md) · [K19 · Secret brokering](K19-secret-brokering.md) · **Break-and-Fix lab:** [L21 · Canary & detection](../../labs/L21-canary-detection/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K29 · Red teaming & evaluation harnesses](K29-red-teaming-evals.md) · [📚 Part 7B](README.md) · [Next: D12 · Secure AI development lifecycle ➡](../operating/D12-secure-ai-sdlc.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
