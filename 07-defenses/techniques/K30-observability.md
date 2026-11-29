<!-- asp:meta id=K30 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Agent observability & audit trails

> **ASP-K30** · 🟡 201 · Family: detection & response · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Traditional API logs (`POST /api/chat 200 OK`) cannot answer the single question an incident responder asks after an AI breach: *"Why did the agent run `send_email` or `rm`, and which untrusted chunk convinced it?"*** **Agent observability & audit trails** wrap every LLM call, RAG chunk fetch, sub-agent handoff, policy denial, and external tool execution inside **correlated provenance traces (OpenTelemetry GenAI conventions)** — stored **outside the agent's writable sandbox (`append-only`)** with secrets scrubbed beforehand (`K19`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Session["🧠 Agent Turn (trace_id · user · act)"] --> Spans["🟨 Emits Linked Span Tree (OTel GenAI + asp.*):<br/>• gen_ai.request.model + gen_ai.usage.*_tokens<br/>• asp.prompt_id + asp.rag.chunk_ids (spans only)<br/>• asp.policy.decision (allow/deny + reason)<br/>• gen_ai.tool.name + redacted_args"]:::control
    Spans --> Scrub["🟨 Tier 1 Pre-Log Redactor (K19)<br/>(opt-in message capture OFF; strips PII/keys)"]:::control
    Scrub --> Store["🟩 Tier 1 Append-Only SIEM + Rules<br/>(Tier 2: KMS-Encrypted WORM Vault for IR)"]:::trusted
    Store --> Rules["🚨 SIEM Detections: Canary Hits +<br/>Untrusted -> Private -> Sink Transitions"]:::untrusted
```

Notice the golden rule shared with classic forensics (`F20`): **the agent running in the sandbox must NEVER hold write or delete access to its own audit logs (`append-only remote sink`).**

## How it works

1. **Correlate causality across whole trajectories (`gen_ai.*` + custom `asp.*` namespace):** Emit standard **[OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)** (`gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.tool.name`) paired cleanly with explicitly namespaced security extension attributes (`asp.prompt_id`, `asp.policy.decision`, `asp.rag.chunk_ids`, `asp.taint_labels`, `asp.source_artifact_id`, `asp.origin_trace_id`, `asp.session.usd_cost`), `trace_id`, caller `user_id`, and delegated agent `act` (`D10`). Persisting `asp.source_artifact_id` / `asp.origin_trace_id` onto saved memory/RAG/CRM artifacts lets SOC teams trace delayed second-order compromises (`trace_1 -> trace_2`, `D13`). **Cardinality rule:** attach unbounded IDs (`asp.rag.chunk_ids`, `user_id`, `asp.source_artifact_id`) strictly to **traces/logs**, never as Prometheus/OTel **metric labels** (`or collectors explode on cardinality`).
2. **Record *both* allowed and blocked policy decisions (`D13`, `Lab L21`):** Log every `Decision.deny(reason)` from `LabPolicy.check()`, `prepare_tools()`, and `filter_output()` with rule ID and redacted target metadata. Because **multi-collector `tail_sampling`** splits long agent traces unless fronted by a stateful `trace_id` load-balancing exporter (`and risks OOM on long decision_wait buffers`), **either emit security denials and canary hits on a parallel 100%-retained structured log stream (`D13`) OR deploy trace-ID-affinity routing + bounded collector memory before `tail_sampling`**.
3. **Separate Tier 1 SIEM telemetry from Tier 2 encrypted forensic vaults (`D13`, `F20`, `D15`):**
   - **Tier 1 · Low-sensitivity SIEM spans:** Keep `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` **opt-in / disabled by default**, strip `.env` values, bearer tokens, and raw PII beforehand (`K19`), and never dump raw secrets into analytics ClickHouse indices (`DeepSeek` / `Moltbook`, `A14`).
   - **Tier 2 · Break-glass WORM forensic vault:** When `D13` triggers incident containment, snapshot full decrypted artifacts strictly into an **envelope-encrypted (`separate KMS key`), WORM-locked evidence bucket** with SHA-256 chain-of-custody digests, strict break-glass IAM, and short TTL (`resolving privacy vs forensics cleanly`).
4. **Ship high-signal SIEM correlation rules (`D13`, `B14`, `Lab L21`):** Query structured audit trails (`Splunk` / `KQL` / `Sigma`) using exact defined span attributes (`gen_ai.*` + `asp.*`):
   - **Canary triggers (`L21`):** `event.category == "ai_egress"` AND `asp.canary_match == true` (`CRITICAL`, immediate session kill).
   - **Trifecta escalation chain (`trace_id` correlation):** same `trace_id` logging `"UNTRUSTED" in asp.taint_labels` → `"SECRET" in asp.taint_labels` → `asp.policy.decision == "deny"` (or external egress attempt).
   - **Automated intrusion cadence (`GTG-1002`, `B14`):** anomalous non-interactive `gen_ai.tool.name` burst rates, parallel internal SSH/API enumeration, or `node`→`claude`/`gemini` local CLI spawns (`D09`).
   - **Manifest & config drift (`K16`, `L13`):** unexpected `tools/list` SHA-256 mismatch or protected config-write denials.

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
