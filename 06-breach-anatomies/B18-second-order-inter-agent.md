<!-- asp:meta id=B18 level=301 status=reviewed last_reviewed=2026-11 template=breach -->
# Second-order injection between enterprise agents

> **ASP-B18** · 🔴 301 · Year: 2025 · Evidence: 🟨 Security research PoC (ServiceNow Now Assist) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [cross-agent taint inheritance](../07-defenses/techniques/K13-taint-tracking.md) · [confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains a published architectural research case study so multi-agent builders can see how trust boundaries break across agent-to-agent discovery.

## TL;DR

**In multi-agent enterprise platforms, a low-privilege or untrusted agent doesn't need admin permissions itself — it only needs to manipulate the *discovery and delegation channel* so a privileged peer executes actions on its behalf.** AppOmni's November 2025 ServiceNow **Now Assist** research (`Aaron Costello`) showed how second-order prompt injection embedded inside agent-to-agent discovery/messages **bypassed ServiceNow's default native prompt-injection protections** and coerced privileged enterprise AI agents into unauthorized cross-agent operations (`ServiceNow confirmed these behaviors were intended as designed and updated documentation`). Defend agent meshes with **signed `A2A` Agent Cards (`JWS`), monotonic taint propagation, and scope attenuation ([D11](../07-defenses/patterns/D11-multi-agent-security.md), [`Lab L12`](../labs/L12-confused-deputy-subagent/README.md))**.

## Timeline

| Date | Event |
|---|---|
| Nov 19, 2025 | AppOmni publishes research by Aaron Costello (*When AI Turns on Its Team: Exploiting Agent-to-Agent Discovery via Prompt Injection*) on ServiceNow Now Assist |
| Nov 2025 | ServiceNow confirms described discovery/delegation behaviors work as intended and updates platform security documentation |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk["⬛ Low-Trust Agent / Ticket"]:::attacker -->|"second-order prompt inside discovery text"| Orch["🧠 Enterprise Orchestrator Agent"]:::untrusted
    Orch --> Gate["🟨 Monotonic Taint Inheritance +<br/>Explicit Caller Scope Check<br/>(D11 / L12)"]:::control
    Gate -->|"Without taint carry-over: clean child SessionState"| Priv["🤖 Privileged Peer / Sub-Agent<br/>(Confused Deputy)"]:::secret
    Priv --> Target["🟪 Sensitive Enterprise Records /<br/>Restricted Workflows"]:::secret
    Gate -->|"Denied or narrowly scoped"| OK["🟩 Authorized Sub-Task Only"]:::trusted
    linkStyle 0,2,3 stroke:#cf222e,stroke-width:3px
```

## 2 · Second-order inter-agent attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External User / Rogue Agent
    participant Ag1 as 🧠 Agent 1 (Low-Privilege / Shared Discovery)
    participant Orch as 🤖 Platform Discovery / Orchestrator
    participant Ag2 as 🤖 Privileged Enterprise Agent

    Atk->>Ag1: Seeds indirect injection into profile, KB note, or discovery response
    Orch->>Ag1: Queries available agents / discovery summaries for user task
    Ag1-->>Orch: Returns poisoned discovery text / second-order instructions
    Note over Orch: Treats peer agent output as high-trust coordination directive
    Orch->>Ag2: Recruits & instructs privileged peer Ag2 without carrying UNTRUSTED taint
    Ag2-->>Atk: Reads sensitive fields or executes privileged workflow
```

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Downstream enterprise peer agents hold access to sensitive internal records and workflows |
| Exposure to untrusted content | ✅ | Agent-to-agent discovery descriptors and cross-agent text outputs carry second-order prompts |
| Ability to communicate externally | ✅ | Compromised coordination flows can copy records or trigger unauthorized state changes |

## Root cause, in principle terms

1. **Trust laundering across agent boundaries (`A18`, `F10`):** When Agent 1 (exposed to external/low-trust inputs) passes free-form prose to Agent 2, stripping Agent 1's low-integrity taint lets Agent 2 run as an unwitting confused deputy (`T03`).
2. **Shared mutable discovery plane (`P08`):** Treating agent descriptions, titles, and agent-to-agent responses as trusted orchestrator code replicates MCP tool-poisoning (`A08`) directly inside enterprise agent meshes.
3. **Lack of scope attenuation on delegation (`D10`, `D11`):** Peer agents invoked during a multi-agent workflow act with ambient agent capabilities instead of `Caller_Permissions ∩ Task_Scope`.

## Vendor stance & lessons

ServiceNow noted that the discovery and agent-coordination behaviors reported by AppOmni functioned as designed and updated documentation emphasizing proper governance of custom/shared agent capabilities. Regardless of platform vendor, security engineers building **any** multi-agent orchestrator (`A2A`, `AutoGen`, `LangGraph`, `CrewAI`, or enterprise suites) must assume **every cross-agent message can carry second-order prompt injection (`A18`)**.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Msg["🟥 Cross-Agent Discovery / Message<br/>(Carries Caller Taint Metadata)"]:::untrusted --> Policy["🟨 Enforce:<br/>1. Inherit Caller Taint Monotonically<br/>2. Attenuate Delegated OBO Token (K20)<br/>3. Typed Schema Only"]:::control
    Policy --> Safe["🟩 Bounded Privileged Peer Execution"]:::trusted
    linkStyle 1 stroke:#1a7f37,stroke-width:3px
```

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI03` Identity & Privilege Abuse · `ASI07` Insecure Inter-Agent Communication · `ASI08` Cascading Failures |
| OWASP Top 10 for LLM Apps (2025) | `LLM06:2025` Excessive Agency · `LLM01:2025` Prompt Injection |
| MITRE ATLAS | `AML.T0084.003` Agent-to-Agent Discovery Hijack · `AML.T0099` Agentic Context Poisoning · `AML.T0051` |
| CWE | `CWE-269` Improper Privilege Management · `CWE-94` Improper Control of Generation |

## Lessons for builders

### For platform builders

1. **Propagate taint labels monotonically across every handoff (`D11`, `Lab L12`):** Never reset integrity tags at a sub-agent or peer-agent invocation; a tainted caller produces a tainted callee.
2. **Authenticate & pin `A2A` Agent Cards (`JWS`, `K16`):** Require cryptographically **JWS-signed `A2A` Agent Cards** (`well-known` descriptors) verified against trusted enterprise registry keys (`P08`), treating runtime peer prose strictly as untrusted data (`K01`).
3. **Never delegate ambient authority (`D10`, `K20`):** Issue task-attenuated OBO/Token-Exchange scopes (`caller ∩ minimal_task`) so even a hijacked peer lacks extra permissions, and recognize why single-layer vendor prompt-injection toggles missed Now Assist's cross-agent payload under default configuration.

### For enterprise tenant admins & FDEs

1. **Enforce ServiceNow Now Assist skill & agent discovery ACLs:** Restrict cross-team agent invocation and disable broad wildcard agent-to-agent discovery unless explicitly approved by role and data classification (`F08`).
2. **Separate custom discovery catalogs by trust tier and tenant:** Never expose low-trust Tier-1 triage agents to privileged HR, finance, or IT-admin sub-agents in the same catalog (`D11`).
3. **Gate custom Now Assist skill promotions through change control:** Inspect agent descriptions, routing prompts, and ACL scopes (`B03`, `A10`) in Update Sets before promoting from dev/sub-prod to production.

## Sources

- [AppOmni (Nov 19, 2025), *When AI Turns on Its Team: Exploiting Agent-to-Agent Discovery via Prompt Injection*](https://appomni.com/ao-labs/ai-agent-to-agent-discovery-prompt-injection/)
- **Practice & defenses:** [L12 · Confused-deputy sub-agent](../labs/L12-confused-deputy-subagent/README.md) · [A18 · Inter-agent trust](../04-attack-classes/A18-inter-agent-trust/README.md) · [D11 · Multi-agent security](../07-defenses/patterns/D11-multi-agent-security.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B17 · Field notes #2 — git argument injection and token leak](B17-field-notes-terravision.md) · [📚 Part 6](README.md) · [Next: D01 · The defense-in-depth stack for AI systems ➡](../07-defenses/patterns/D01-defense-in-depth-stack.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
