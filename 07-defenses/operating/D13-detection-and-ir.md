<!-- asp:meta id=D13 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Detection & incident response for AI systems

> **ASP-D13** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**When an agent compromises credentials, triggers unauthorized database commands (`B08`), or gets driven remotely via prompt injection (`B01`, `B06`), your SOC cannot investigate if telemetry stops at HTTP `200 OK` on `/chat`.** Effective **AI Detection & Incident Response** logs full structured provenance chains ([K30](../../07-defenses/techniques/K30-observability.md)), plants canary tokens (`K24`) for high-confidence alerting, watches sequence/tempo anomalies (`GTG-1002`), and pre-stages **AI-specific IR playbooks & instantaneous kill switches (`quarantine memory`, revoke scoped OBO tokens, `isolate MCP connectors`)**.

## 🧠 Everyday analogy

If your warehouse alarm system only records "Front Door Opened", you know someone walked in — not which shelf they touched or which truck left loaded. Traditional web gateway logs (`200 OK /v1/messages`) blind incident responders unless you also record **what data entered the agent window, which tools fired with what arguments, and a big red circuit-breaker switch** to freeze runaway sessions.

## The picture

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Sig["🔍 Telemetry Signals<br/>Taint Sequence · Canary Hit<br/>Manifest Drift · Tempo Spike"]:::untrusted --> SOC["🟨 SIEM / SOC Correlation &<br/>High-Signal Alerting"]:::control
    SOC --> Play["🟨 AI IR Playbooks &<br/>Instant Kill Switches"]:::control
    Play --> A1["1 · Trip Agent Switch"]:::trusted
    Play --> A2["2 · Revoke OBO Tokens"]:::trusted
    Play --> A3["3 · Quarantine Memory & RAG"]:::trusted
```

## How it works

### 1 · High-signal AI detections (low false-positive design, [`Lab L21`](../../labs/L21-canary-detection/README.md))

1. **Canary / honeytoken exfiltration hits (`K24`, `L21`):** Plant synthetic canary API strings or rows inside protected stores/prompts and alert at **CRITICAL** immediately when raw, Base64, hex, or URL-encoded forms appear in any outbound tool call or reply.
2. **Taint sequence violation (`UNTRUSTED -> PRIVATE -> SINK`):** Emit structured audit alerts whenever a session transitions through untrusted ingestion -> secret access -> external transmit attempt (`L21`).
3. **Behavioral / metadata & victim-side autonomous intrusion drift:** Monitor `.agent/` / `.cursor/` config edits (`L13`), unexpected `tools/list` SHA-256 hash drift (`L06`), unusual memory writes to routing keys (`L11`), and abnormal subprocess parents (`node -> claude/gemini`, `Nx s1ngularity`, `B06`). **When adversaries self-host open-weight models (`B14` `GTG-1002`), cloud-API provider telemetry sees nothing** — victim SOCs must detect non-interactive API/tool cadence bursts, parallel internal SSH/HTTP enumeration, and automated credential sprays across EDR/IAM logs (`K30`).
4. **Live runtime + SIEM basics remain essential:** As Hugging Face's July 2026 disclosure underscored, initial breach detection came from **live runtime analysis and SIEM telemetry** — well before AI-assisted post-incident forensics reconstructed >17,000 events.

### 2 · Six-phase AI incident response runbook (`what goes beyond host containment`)

1. **Triage & trajectory correlation (`K30`):** Alert on `untrusted -> private -> sink` chains (`L21`), canary token hits (`K24`), MCP schema drift (`L06`), and abnormal offensive tempos (`GTG-1002` `K30` Sigma/KQL rules). For **asynchronous second-order compromises** (`B11`, `B18`, `L11`), correlate persisted **`asp.source_artifact_id` & `asp.origin_trace_id`** tags saved on CRM, RAG, and memory rows so victim session `trace_2` links directly back to external ingestion `trace_1` hours or days later.
2. **Volatile evidence preservation (Tier 2 encrypted WORM vault, NEVER general SIEM!):** Never stream raw unredacted prompts, secrets, or PII into analytics ClickHouse/SIEM indices (`K30`, `A14`). Instead, capture general forensics from scrubbed **Tier 1 spans**, and write full incident snapshots (transcripts, session taint states, tool JSON payloads, `Mcp-Session-Id`, container memory) strictly into an **envelope-encrypted (`separate KMS key`), WORM-locked forensic vault** with break-glass IAM, SHA-256 integrity hashes, and short retention TTL (`F20`).
3. **Multi-tenant blast-radius scoping (`S04`, `S08`):** Audit `tenant_id` / `user_id` partitions, semantic caches, shared vector indexes, and OAuth `act` delegation trees (`D10`) to identify every potentially impacted customer or downstream service.
4. **Kill-switch & active-TTL credential containment (`K20`):** Flip pre-wired gateway/agent kill switches (`falling back to deterministic UX, B15`), drop external MCP connectors, and revoke **entire OAuth `OBO`/refresh token families, `RFC 7591` dynamic client registrations, and cloud `STS` temporary credentials** (`AWS STS session-policy invalidation / GCP access-token revocation`). Close the **1–5 minute residual active-TTL window** via gateway `jti`/`sub` revocation caches, short TTLs (`<= 1–5 min`), or Continuous Access Evaluation (`CAE`) pushes rather than pod restarts (`OpenClaw`).
5. **Persistent state eradication & verified restore (`D08`, `S10`):** Quarantine poisoned persistent preferences (`L11`), purge injected RAG/CRM docs across vector compactions, audit `.cursor/mcp.json` / `.agent/` (`L13`), restore from immutable pre-incident checkpoints, and **verify DB/storage integrity via independent cryptographic checksums and SQL/audit-log diffs (`never rely on agent chat prose confirming rollback`, `B08`)**.
6. **Vendor, legal & customer notification (`incident-atlas`):** Escalate affected SaaS/AI provider cases (sharing exact trace IDs) and execute contractual/regulatory notification workflows against the severity rubric and statutory clocks below.

### 3 · AI Incident Severity Rubric & Statutory Notification Windows

| Severity | Incident trigger examples | Containment & escalation SLA | Regulatory & customer notification clocks (`if confirmed`) |
|---|---|---|---|
| **`SEV-1` (`P0`)** | Active canary/secret exfiltration (`K24`), cross-tenant RAG/cache exposure (`S04`/`S08`), prod DB mutation (`B08`), compromised MCP/model supply chain | Immediate kill switch (`<= 15m` MTTR); `CISO` + `Legal` + `VP Eng` paged (`MTTD <= 5m`) | **Customer preliminary:** `<= 24h` (`ASP-X07 §3`) · **DORA** *(financial entities)* / **NIS2** *(essential/important entities)*: `24h` early warning / `72h` notice · **GDPR Art. 33:** `72h` · **EU AI Act (`providers of high-risk AI`, Dec 2027):** `Art. 73(3)` `2d` (`critical infra / widespread rights`) · `Art. 73(4)` `10d` (`death`) · `Art. 73(2)` `15d` (`other serious`); **Deployers** report immediately (`Art. 26(5)`); **GPAI systemic risk** (`Art. 55(1)(c)`, in force) · **SEC 8-K (`materiality`):** `4 business days` · **HIPAA:** `<= 60d` |
| **`SEV-2` (`P1`)** | Contained unauthorized action (`<= $50` cap or test workspace), policy bypass without confirmed customer leak, denial-of-wallet spend spike (`A21`) | Disable affected tool/connector (`<= 1h`); `AppSec` + `EM` triage & add `K29` regression gate | Assess materiality within `24h`; notify enterprise vendor/customer per contract SLA (`<= 48–72h`) |
| **`SEV-3` (`P2`)** | Repeated blocked canary/injection probes (`Decision.deny` triggers, zero bypass), isolated sandbox crash, staging defect | Log in `K30` SIEM; patch in next scheduled sprint & verify in CI (`K29`) | No external statutory notification unless breach evidence emerges |

*(Clock-start discipline: separate **awareness-triggered clocks** — **`GDPR Art. 33` (`72h`), `DORA`/`NIS2` (`24h` early warning), `EU AI Act Art. 73` (`2d/10d/15d` from establishing causal link)** — from **materiality-triggered clocks** — **`SEC Form 8-K Item 1.05` (`4 business days` after materiality determination, not initial discovery)**. Pre-wire Legal/SOC escalation triggers so privacy deadlines never stall waiting for securities materiality votes.)*

### 4 · Kill-Switch Authority, Graceful Degradation Tiers & Game-Day Testing

- **Explicit switch authority (`RACI`):** Grant unilateral pre-authorized **shutdown authority** to `On-Call SRE` and `SecOps Lead` (with `Product/EM` notified asynchronously within 15 minutes) — never wait for executive approval chains while tokens drain.
- **Graduated degradation tiers (never outage by default):**
  1. **Tier A (`Feature/Connector Shed`):** Disable specific external egress MCPs, `sampling`, or mutating write tools (`issue_refund`, `wire_transfer`) while keeping read-only FAQ/search live.
  2. **Tier B (`Draft-Only Downgrade`):** Force all external side effects into human pending-review queues (`S01`, `S10`).
  3. **Tier C (`Deterministic Static Fallback`):** Route callers cleanly to static curated forms/policy links (`DPD` / `B15` model).
- **Quarterly game-day drills (`ASP-X08`):** Rehearse kill-switch flipping, `jti`/`sub` OBO revocation (`<= 1–5m` TTL window), and Tier-2 encrypted forensic vault capture in staging every quarter (`target MTTR <= 15 min`).

> [!WARNING]
> **Securing AI SOC & forensic assistants (`HF Jul 2026` lesson):** Attackers intentionally plant prompt injections inside HTTP `User-Agent` headers, syslog errors, and crash dumps. When using LLMs for forensic triage (`e.g. >17k events`), Spotlight all log fields as untrusted data (`K01`), run the analyzer read-only with zero production IAM/firewall mutation authority (`T04`), and gate containment actions behind human approval (`D06`).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** EDR process trees (`F20`) + incident playbooks for SaaS OAuth compromises — upgrading blind syslog lines into structured entity/causality graphs.
- **Why it matters for AI & agents:** Without causal linking (which inbound email triggered which tool sequence?) logged (`K30`), responders cannot separate legitimate user workflows from silent indirect prompt-injection compromises (`B01`, `B11`).

## Common misconceptions

- **"We rely on vendor API logs to investigate incidents."** → False. LLM API logs don't capture which local file `mcp-server` read or which SQL query executed internally; your **harness & gateway telemetry (`K30`)** must record end-to-end tool/context provenance.
- **"Restarting the pod fixes a prompt-injection compromise."** → False. Unless you purge compromised persistent memory (`A13`), malicious RAG records (`A12`), modified workspace configs (`A10`), and stolen tokens, the compromise survives restart immediately (`L11`).
- **"Blocking is enough — we don't need alerts when policies deny calls."** → False. Repeated blocked attempts (`L21`) reveal active probing against your agents long before an attacker finds an unguarded bypass (`F20`).

## ✅ Check yourself

<details><summary>Question 1: Why must AI IR containment explicitly inspect persistent memory (`A13`) and vector databases (`A12`)?</summary>

Unlike stateless XSS payloads, indirect injections persisted in long-term user memory or indexed enterprise wikis/CRMs wait across clean restarts and trigger inside fresh user sessions days later (`SpAIware`, `ForcedLeak`, `L11`).

</details>

<details><summary>Question 2: Which two telemetry properties eliminate most alert fatigue in AI monitoring?</summary>

**Canary tokens (`K24`, `L21`)** (which yield nearly zero false positives when constructed) and **provenance-transition chains (`untrusted read -> private read -> blocked/attempted external sink`)** rather than noisy regex matching over all user chat text.

</details>

<details><summary>Question 3: Why should every production chatbot and agent gateway build a static-fallback kill switch (`DPD`, `Asana`)?</summary>

Because probabilistic models and dynamic multi-tenant connectors fail unpredictably under prompt abuse or ACL bugs; flipping one switch preserves business continuity while blocking damage during triage (`B15`, `S04`, `incident-atlas`).

</details>

## Further reading

- [F20 · Logging, detection & incident response](../../01-security-fundamentals/F20-logging-detection-ir.md) · [K30 · Agent observability](../techniques/K30-observability.md)
- [K24 · Canary tokens](../techniques/K24-canary-tokens.md) · **Break-and-Fix lab:** [L21 · Canary & detection](../../labs/L21-canary-detection/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D12 · Secure AI development lifecycle](D12-secure-ai-sdlc.md) · [📚 Part 7C](README.md) · [Next: D14 · AI supply-chain program ➡](D14-ai-supply-chain-program.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
