<!-- asp:meta id=D13 level=201 status=draft last_reviewed=2026-11 template=concept -->
# Detection & incident response for AI systems

> **ASP-D13** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

## TL;DR

**When an agent compromises credentials, triggers unauthorized database commands (`B08`), or gets driven remotely via prompt injection (`B01`, `B06`), your SOC cannot investigate if telemetry stops at HTTP `200 OK` on `/chat`.** Effective **AI Detection & Incident Response** logs full structured provenance chains ([K30](../../07-defenses/techniques/K30-observability.md)), plants canary tokens (`K24`) for high-confidence alerting, watches sequence/tempo anomalies (`GTG-1002`), and pre-stages **AI-specific IR playbooks & instantaneous kill switches (`quarantine memory`, `revoke scoped OBO tokens`, `isolate MCP connectors`)**.

## 🧠 Everyday analogy

If your warehouse alarm system only records `"Front Door Opened"`, you know someone walked in — not which shelf they touched or which truck left loaded. Traditional web gateway logs (`200 OK /v1/messages`) blind incident responders unless you also record **what data entered the agent window, which tools fired with what arguments, and a big red circuit-breaker switch** to freeze runaway sessions.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Sig["🔍 Telemetry Signals:<br/>• Untrusted -> Private -> Sink trace<br/>• Canary token hit (K24 / L21)<br/>• Config / MCP manifest hash drift<br/>• Rapid automated offensive tempo"]:::untrusted --> SOC["🟨 SIEM / SOC Correlation &<br/>High-Signal Alerting (K30)"]:::control
    SOC --> Play{"🟨 AI IR Playbooks &<br/>Instant Kill Switches"}:::control
    Play --> A1["1 · Trip Agent / Gateway Switch"]:::trusted
    Play --> A2["2 · Revoke OBO / Token Family"]:::trusted
    Play --> A3["3 · Quarantine Poisoned Memory & RAG"]:::trusted
```

## How it works

### 1 · High-signal AI detections (low false-positive design, [`Lab L21`](../../labs/L21-canary-detection/README.md))

1. **Canary / honeytoken exfiltration hits (`K24`, `L21`):** Plant synthetic canary API strings or rows inside protected stores/prompts and alert at **CRITICAL** immediately when raw, Base64, hex, or URL-encoded forms appear in any outbound tool call or reply.
2. **Taint sequence violation (`UNTRUSTED -> PRIVATE -> SINK`):** Emit structured audit alerts whenever a session transitions through untrusted ingestion -> secret access -> external transmit attempt (`L21`).
3. **Behavioral / metadata drift:** Monitor `.agent/` / `.cursor/` config edits (`L13`), unexpected `tools/list` SHA-256 hash drift (`L06`), unusual memory writes to routing keys (`L11`), and abnormal subprocess parents (`node -> claude/gemini`, `Nx s1ngularity`, `B06`).
4. **Live runtime + SIEM basics remain essential:** As Hugging Face's July 2026 disclosure underscored, initial breach detection came from **live runtime analysis and SIEM telemetry** — well before AI-assisted post-incident forensics reconstructed >17,000 events.

### 2 · AI-specific IR playbooks (what goes beyond standard host containment)

1. **Pre-wired emergency kill switches:** Single config flag / API gateway rule capable of disabling autonomous tool calls, dropping external MCP servers, or reverting customer-facing chatbots cleanly to static fallback (`DPD`, `B15`).
2. **Scoped credential & token-family revocation (`K20`):** Revoke the exact OAuth `OBO` token family and downstream MCP client credentials (`OpenClaw`, `D10`) — not just killing one stateless pod while a refresh token stays alive.
3. **Rollback poisoned state (memory, RAG, & shared rules):** Simply killing the compromised container leaves Day-1 poisoned preferences (`L11`), malicious CRM/RAG chunks (`L10`), or modified `.cursor/mcp.json` (`B05`) sitting patiently on disk to re-infect the next clean session! Purge & restore from immutable pre-incident snapshots (`D08`).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** EDR process trees (`F20`) + incident playbooks for SaaS OAuth compromises — upgrading blind syslog lines into structured entity/causality graphs.
- **Why it matters for AI & agents:** Without causal linking (`which inbound email triggered which tool sequence?`) logged cleanly (`K30`), responders cannot separate legitimate user workflows from silent indirect prompt-injection compromises (`B01`, `B11`).

## Common misconceptions

- **"We rely on vendor API logs to investigate incidents."** → False. LLM API logs don't capture which local file `mcp-server` read or which SQL query executed internally; your **harness & gateway telemetry (`K30`)** must record end-to-end tool/context provenance.
- **"Restarting the pod fixes a prompt-injection compromise."** → False. Unless you purge compromised persistent memory (`A13`), malicious RAG records (`A12`), modified workspace configs (`A10`), and stolen tokens, the compromise survives restart immediately (`L11`).
- **"Blocking is enough — we don't need alerts when policies deny calls."** → False. Repeated blocked attempts (`L21`) reveal active probing against your agents long before an attacker finds an unguarded bypass (`F20`).

## ✅ Check yourself

<details><summary>Question 1: Why must AI IR containment explicitly inspect persistent memory (`A13`) and vector databases (`A12`)?</summary>

Unlike stateless XSS payloads, indirect injections persisted in long-term user memory or indexed enterprise wikis/CRMs wait across clean restarts and trigger inside fresh user sessions days later (`SpAIware`, `ForcedLeak`, `L11`).

</details>

<details><summary>Question 2: Which two telemetry properties eliminate most alert fatigue in AI monitoring?</summary>

**Canary tokens (`K24`, `L21`)** (which yield nearly zero false positives when constructed cleanly) and **provenance-transition chains (`untrusted read -> private read -> blocked/attempted external sink`)** rather than noisy regex matching over all user chat text.

</details>

<details><summary>Question 3: Why should every production chatbot and agent gateway build a static-fallback kill switch (`DPD`, `Asana`)?</summary>

Because probabilistic models and dynamic multi-tenant connectors fail unpredictably under prompt abuse or ACL bugs; flipping one switch cleanly preserves business continuity cleanly while blocking damage during triage (`B13`, `B15`).

</details>

## Further reading

- [F20 · Logging, detection & incident response](../../01-security-fundamentals/F20-logging-detection-ir.md) · [K30 · Agent observability](../techniques/K30-observability.md)
- [K24 · Canary tokens](../techniques/K24-canary-tokens.md) · **Break-and-Fix lab:** [L21 · Canary & detection](../../labs/L21-canary-detection/README.md)

---
[⬅ Back to Part 7C](README.md) · [🏠 Home](../../README.md)
