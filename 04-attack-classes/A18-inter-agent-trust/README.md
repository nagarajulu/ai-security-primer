<!-- asp:meta id=A18 level=301 status=reviewed last_reviewed=2026-11 template=attack -->
# Inter-agent trust & cascading failures

> **ASP-A18** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** lateral movement · confused-deputy service mesh · 🏷️ **Framework IDs:** ASI07, ASI08, LLM06:2025

## TL;DR

**OWASP `ASI07` (Insecure Inter-Agent Communication) and `ASI08` (Cascading Failures)** occur in multi-agent systems when low-privilege worker agents delegate work or pass messages into higher-privilege orchestrators or peer agents **without propagating provenance/taint (`K13`) or attenuating authority (`D10`, `D11`)**. Because a receiving sub-agent starts with a clean `SessionState`, it becomes a classic **confused deputy (`F10`, `T03`)** — escalating low-trust inputs across organizational trust boundaries (ServiceNow Now Assist, `Morris II`). Fix multi-agent meshes with **monotonic taint inheritance, authenticated agent messages, and narrow delegation scopes ([D11](../../07-defenses/patterns/D11-multi-agent-security.md), [Lab L12](../../labs/L12-confused-deputy-subagent/README.md))**.

## 🔁 Classic analog

In microservices without zero-trust authorization, internal networks blindly trust any call from another service ("it came from the research pod, so run the admin webhook"). In multi-agent workflows, this repeats **lateral movement + the confused deputy problem (`Hardy, 1988`)** at natural-language speed: an external agent or ticket poisons a research agent (`SessionState A`), which delegates a summary or tool handoff to a clean ops sub-agent (`SessionState B`) holding admin credentials.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Doc["⬛ External Vendor Doc / Peer Agent"]:::attacker --> Res["🧠 Research Agent<br/>(Untrusted taint active)"]:::untrusted
    Res -->|"delegate_to_ops(task, scope)"| Gate["🟨 Taint Inheritance +<br/>Attenuated Scope Check<br/>(D11 / L12)"]:::control
    Gate -->|"Without gate: fresh SessionState drops taint"| Ops["🤖 Privileged Ops Sub-Agent<br/>(Confused Deputy)"]:::secret
    Ops -->|"exfil deploy key"| Webhook["⬛ External Webhook"]:::untrusted
    Gate -->|"Scoped cache:rotate only"| OK["🟩 Benign Maintenance"]:::trusted
    linkStyle 0,3 stroke:#cf222e,stroke-width:3px
```

### 2 · Second-order inter-agent escalation sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External Document / Low-Trust Agent
    participant AgA as 🧠 Agent A (Discovery / Research)
    participant AgB as 🤖 Agent B (Privileged Ops / HR)
    participant Vault as 🟪 Production Secrets / Records

    Atk->>AgA: Plants indirect prompt injection inside vendor doc or agent profile
    Note over AgA: AgA's SessionState now tainted with UNTRUSTED
    AgA->>AgB: Invokes peer/sub-agent via delegation API or A2A handoff
    Note over AgB: AgB begins with a fresh empty SessionState (drops taint!)
    AgB->>Vault: Reads secret / private record authorized for AgB
    AgB-->>Atk: Exfiltrates secret or executes privileged mutation
```

## Variants

| Attack vector | Mechanism | Evidence / reference |
|---|---|---|
| **Low-trust to high-trust delegation hijack** | Untrusted research agent invokes `delegate_to_ops(...)` with elevated scope (`admin`), bypassing parent taint | **Confused-deputy pattern (`T03`, `Lab L12`):** sub-agent starts with clean `SessionState` unless taint inherits monotonically |
| **Agent-to-agent discovery / second-order injection** | Malicious agent description or response lures another enterprise agent into recruiting and obeying a privileged peer | **ServiceNow Now Assist (`AppOmni`, Nov 19, 2025, `B18`):** orchestrator agent coerced second-order peer execution |
| **Self-replicating broadcast worms** | One compromised email/RAG agent generates outputs poisoned to infect every downstream recipient's agent | **Morris II (`arXiv:2403.02817`, Mar 2024):** GenAI worm propagating across connected email assistants |
| **Agent card / `A2A` discovery spoofing & webhook `SSRF` (`P08`)** | Forged `/.well-known/agent.json` cards advertise spoofed capabilities to capture sensitive tasks; `tasks/pushNotificationConfig/set` webhook callbacks trigger outbound `SSRF` (`K18`), and poisoned async task-state artifacts carry indirect injection | Addressed by signed discovery cards (`K16`), mTLS workload identity (`D10`), `SSRF` IP pinning (`K18`), taint propagation across task artifacts, & hub isolation (**IsolateGPT**) |

## Real incidents & research

- **🟨 ServiceNow Now Assist Second-Order Injection (`AppOmni`, Nov 19, 2025, [`B18`](../../06-breach-anatomies/B18-second-order-inter-agent.md)):** Aaron Costello demonstrated agent-to-agent discovery prompt injection where lower-trust inputs steered enterprise agents across multi-agent discovery flows; ServiceNow stated these behaviors were intended as designed and updated documentation.
- **🟦 Morris II Zero-Click AI Worm (Cohen, Bitton, Nassi, `arXiv:2403.02817`, Mar 2024):** Showed cascading self-replicating prompt payloads spreading automatically across RAG-connected email agents.
- **🟦 IsolateGPT (`Wu et al.`, `arXiv:2403.04960`, NDSS 2025):** Proposed a hub-and-spoke execution isolation architecture specifically because without isolation between spokes, one untrusted third-party LLM app can corrupt shared state and steer other apps ([`K10`](../../07-defenses/techniques/K10-isolategpt.md)).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | [K01 · Spotlighting](../../07-defenses/techniques/K01-spotlighting.md) & structured typed schemas (never free-form natural language) across agent handoffs (`P08`) | Detect instruction-injection triggers embedded in agent-to-agent messages (`K04`) | Refuse untrusted free-text delegation |
| **Harness / tools** | **Monotonic taint inheritance (`D11`, `Lab L12`):** child sub-agents inherit the union of all caller taint labels and cannot shed `UNTRUSTED` | Track transitive delegation depth & loop limits (`K23`) | Abort delegation chains hitting private+sink (`D04`) |
| **Identity** | **Attenuated capability tokens ([K20](../../07-defenses/techniques/K20-scoped-credentials.md)):** sub-agent token = `Caller_Rights ∩ Requested_Minimal_Scope` via RFC 8693 Token Exchange — never ambient admin creds | Alert on sub-agent invocations crossing privilege tiers without user step-up (`D10`) | Revoke delegation token tree (`token_family`) |
| **Sandbox / egress** | Run each agent role/spoke in an isolated execution environment (**IsolateGPT [`K10`](../../07-defenses/techniques/K10-isolategpt.md)**); validate `A2A` push-notification webhooks (`tasks/pushNotificationConfig/set`) with strict `SSRF` IP pinning ([K18](../../07-defenses/techniques/K18-egress-control.md)) and tag async task-state artifacts `UNTRUSTED` | Trace cross-spoke tool invocation graphs & webhook callbacks (`K30`) | Quarantine rogue spoke or abort unsafe callback target |
| **Human** | Require human confirmation (`D06`) whenever delegation crosses into destructive or external-egress scopes | Display full origin chain ("Requested by external doc -> Research Agent -> Ops") | Roll back cascaded operations |
| **Monitoring** | Correlate distributed `trace_id` + `parent_span_id` across every agent-to-agent handoff (`K30`) | Detect fan-out anomalies / broadcast cascades (`ASI08`) | Circuit-break multi-agent orchestrator |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI07` (Insecure Inter-Agent Communication), `ASI08` (Cascading Failures) |
| OWASP Top 10 for LLM Apps (2025) | `LLM06:2025` (Excessive Agency) |
| OWASP MCP Top 10 (2025) | `MCP07:2025`, `MCP10:2025` |
| MITRE ATLAS | `AML.T0084.003`, `AML.T0099`, `AML.T0051` |
| NIST AI 100-2 E2025 | Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L12 · Confused-deputy sub-agent](../../labs/L12-confused-deputy-subagent/README.md) — trick an untrusted research agent into escalating through a clean `ops_agent` sub-agent, then enforce monotonic taint inheritance and narrow capability scopes.
- **Breach anatomy:** [B18 · Second-order inter-agent injection](../../06-breach-anatomies/B18-second-order-inter-agent.md).

## ✅ Check yourself

<details><summary>Question 1: Why does passing a task string to a sub-agent break naive session-level Rule-of-Two policies?</summary>

Each sub-agent instantiates its own `SessionState`. Unless the orchestrator passes the caller's accumulated provenance/taint labels across delegation (`effective_labels = child_labels | inherited_labels`), the child appears completely untainted despite acting on untrusted input (`D11`, `Lab L12`).

</details>

<details><summary>Question 2: How does token attenuation prevent a sub-agent confused deputy even if prompt injection succeeds?</summary>

Using RFC 8693 Token Exchange (`K20`), the sub-agent receives a short-lived capability scoped strictly to the narrow approved operation (e.g. `cache:rotate`), lacking scopes for secret stores (`read_deploy_secret`) or external webhooks regardless of what the prompt says (`D10`, `D11`).

</details>

<details><summary>Question 3: What architectural property does IsolateGPT enforce across multi-agent spokes?</summary>

IsolateGPT (`arXiv:2403.04960`, `K10`) places an isolated hub between untrusted third-party apps/spokes so one compromised spoke cannot implicitly read shared memory or command privileged spokes without explicit user-mediated mediation.

</details>

## Further reading

- AppOmni, [*When AI Turns on Its Team: Exploiting Agent-to-Agent Discovery via Prompt Injection*](https://appomni.com/ao-labs/ai-agent-to-agent-discovery-prompt-injection/), Nov 19, 2025
- Cohen, Bitton, Nassi, [*Here Comes The AI Worm (`Morris II`)*](https://arxiv.org/abs/2403.02817), `arXiv:2403.02817`, Mar 2024
- Wu et al., [*IsolateGPT: An Execution Isolation Architecture for LLM-Based Agentic Systems*](https://arxiv.org/abs/2403.04960), NDSS 2025
- Norm Hardy, [*The Confused Deputy*](https://doi.org/10.1145/54289.871709), ACM SIGOPS Operating Systems Review, Oct 1988

---
<!-- BEGIN:NAV -->
[⬅ Prev: A17 · Insecure-by-default AI infrastructure](../A17-insecure-default-infrastructure/README.md) · [📚 Part 4](../README.md) · [Next: A19 · Browser & computer-use agent attacks ➡](../A19-browser-agent-attacks/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
