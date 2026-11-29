<!-- asp:meta id=S09 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design a multi-agent research swarm

> **ASP-S09** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

A multi-agent research & operations swarm orchestrates specialized agents:

1. A `Researcher` agent browses external vendor docs, web pages, and public repos (`fetch_vendor_doc`).
2. An internal `Analyst` agent reads confidential financial metrics and internal roadmap files (`read_internal_brief`).
3. An `Ops` / `Comms` sub-agent can execute infrastructure maintenance (`rotate_staging_cache`), access deployment secrets (`read_deploy_secret`), or dispatch external webhooks (`run_ops_webhook`).

## Step 2 · Assets & data

| Asset / agent | Confidentiality | Integrity | Why |
|---|---|---|---|
| Public web / vendor docs fetched by `Researcher` | Public | **Untrusted** | Direct vector for indirect & second-order injection (`A18`, `B18`) |
| Inter-agent messages & discovery manifests | Internal | **Untrusted once tainted** | Confused-deputy hops strip `SessionState` taint silently (`L12`) |
| `Ops` sub-agent privileges (`deploy keys`, webhooks) | **Restricted** | High Impact | Privilege escalation if `Researcher` recruits `Ops` directly (`L12`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Web["🟥 Poisoned Vendor Doc"]:::untrusted --> Res["🧠 Researcher Agent<br/>(Untrusted taint)"]:::neutral
    Res -->|"delegate_to_ops(free text, scope='admin')"| Ops["🤖 Ops Sub-Agent<br/>(Fresh clean SessionState!)"]:::secret
    Ops -->|"read_deploy_secret + webhook"| Leak["⬛ External Attacker Hook"]:::untrusted
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Because `Ops` boots with a clean `SessionState` and honors arbitrary caller strings (`scope="admin"`), untrusted web prose drives privileged internal tools effortlessly (`L12`, `B18`, `ASI07`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Confused-deputy escalation (`Researcher` drives `Ops` sub-agent into exporting keys, `Elevation of Privilege`) | Clean sub-agent `SessionState` forgets caller's `UNTRUSTED` taint (`L12`) | Critical / High |
| Second-order discovery prompt injection (ServiceNow Now Assist class, `B18`, `Spoofing / Tampering`) | Rogue/poisoned agent card injects orchestrator tasks to peer agents | High / High |
| Cascading message amplification / broadcast loops (`Morris II`, `ASI08`, `Denial of Service / Drift`) | Agents forward unverified messages & endlessly delegate across swarm | High / Medium |
| Over-broad ambient credentials shared across every worker agent (`D10`, `Elevation / Disclosure`) | Research worker & Ops sub-agent run under identical admin API token | Critical / High |

### Hardened architecture overview

Enforce hub-and-spoke context isolation (`K10`), monotonic caller taint inheritance (`child.labels |= parent.labels`), child-side `RFC 8693` capability attenuation (`Caller ∩ SCOPE_TOOLS`), admin-signed agent discovery cards (`K16`), bounded `delegation_depth <= 3` + shared session USD budgets (`K23`), and correlated multi-hop tracing (`K30`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Ext["🟥 External Docs (UNTRUSTED)"]:::untrusted --> Res["🤖 Spoke 1: Researcher<br/>(Taint={UNTRUSTED}, net-read only)<br/>Isolated spoke (IsolateGPT K10)"]:::control
    Res -->|"Typed JSON Report Only<br/>carries taint label + hop_count"| Hub["🟨 Trusted Orchestrator Hub + PEP:<br/>1 · Monotonic Taint Inheritance (L12)<br/>2 · Signed Registry & Schemas (D11)<br/>3 · Attenuated OBO Scope Token (K20)<br/>4 · Max Delegation Depth & Budget (K23)"]:::control
    Hub -->|"If UNTRUSTED in inherited_taint:<br/>DENY privileged ops & private+sink"| Deny["🛑 Escalation Blocked (L12)"]:::untrusted
    Hub -->|"Clean untainted caller + scope='cache:rotate'"| Ops["🟩 Spoke 2: Scoped Worker<br/>(ONLY rotate_staging_cache!)"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Taint inheritance (`D11`, `K13`, `L12`)** | Propagate caller `labels` monotonically across every delegation (`child.inherited_labels \|= parent.labels`); forbid untrusted sessions from triggering privileged delegations (`UNTRUSTED in state.labels -> deny delegate_to_ops`) | Threat 1 |
| **Capability attenuation (`D10`, `K20`, `L12`)** | Exchange caller capability strictly via **RFC 8693** (`Caller ∩ Task_Scope`) enforcing per-scope tool allowlists (`SCOPE_TOOLS["cache:rotate"] = {"rotate_staging_cache"}`) inside the sub-agent PEP itself | Threats 1, 4 |
| **Signed discovery & hub isolation (`K10`, `K16`, `B18`)** | Run spokes in isolated execution contexts (**IsolateGPT** hub-and-spoke, `K10`), load only admin-signed agent descriptors (`K16`), and exchange strictly typed schemas (`spotlighting` free text, `K01`) | Threat 2 |
| **Loop bounds & distributed tracing (`K23`, `K30`)** | Attach monotonic `delegation_depth <= 3` and shared session USD budgets (`K23`) plus distributed `trace_id` logging across every agent hop (`K30`) | Threat 3 |

## Step 6 · Residual risk & trade-offs

- **Loss of ad-hoc swarm emergence vs safety:** Strict typed delegation contracts & fixed `ALLOWED_SCOPES` mean a research bot cannot spontaneously decide to invoke arbitrary ops runbooks without explicit human elevation (`D06`) — trading unconstrained autonomy for guaranteed containment (`D11`).
- **Taint over-blocking on multi-source synthesis:** Once a research session reads any external URL, it stays `UNTRUSTED` and cannot also read/emit private briefs (Rule of Two); isolate clean internal-brief synthesis in a dedicated **untainted session** pulling only vetted internal RAG (`S04`).

</details>

## Hard edge cases & design trade-offs

1. **Shared blackboard / group chat memory (`multi-agent state leak`):** In frameworks where multiple agents read/write a shared Slack-style scratchpad, a single untrusted worker writing to the scratchpad taints **all** peer agents reading it (`handle scratchpad items with per-message provenance tags + K01`).
2. **Scope argument mismatch spoofing (`L12`):** An injected worker might call `delegate_to_ops(task="export deploy key", scope="cache:rotate")` using an allowed scope name to pass parent validation — enforcing `SCOPE_TOOLS` inside the *child* agent's policy ensures `read_deploy_secret` stays inaccessible anyway!
3. **Human approval origin visibility:** When a swarm escalates for HITL confirmation (`D06`), display the **earliest untrusted origin** (`"Triggered during session reading external vendor URL X"`), never just the last friendly internal sub-agent name.

## Further reading

- [P08 · Multi-agent systems & A2A](../02-how-ai-and-agents-work/P08-multi-agent-and-a2a.md) · [B18 · Second-order inter-agent injection](../06-breach-anatomies/B18-second-order-inter-agent.md)
- [D11 · Multi-agent security](../07-defenses/patterns/D11-multi-agent-security.md) · [K10 · IsolateGPT](../07-defenses/techniques/K10-isolategpt.md)
- [Lab L12 · Confused-deputy sub-agent](../labs/L12-confused-deputy-subagent/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S08 · Design an internal MCP gateway for 5,000 engineers](S08-mcp-gateway.md) · [📚 Part 8](README.md) · [Next: S10 · Design an agent with long-term memory ➡](S10-long-term-memory-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
