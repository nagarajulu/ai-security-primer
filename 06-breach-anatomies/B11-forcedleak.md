<!-- asp:meta id=B11 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# ForcedLeak — a $5 expired-domain CSP bypass

> **ASP-B11** · 🟡 201 · Year: 2025 · Evidence: 🟧 CVE or vendor-confirmed (patched) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [web platform & CSP hygiene](../01-security-fundamentals/F15-web-platform-security.md) · [second-order injection](../01-security-fundamentals/F12-injection-family-tree.md) · [egress control](../01-security-fundamentals/F17-information-flow-control.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed vulnerability worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

**ForcedLeak** (Noma Security, September 2025; researcher-assigned CVSS `9.4`) demonstrated how an attacker could submit a public **Web-to-Lead** CRM form carrying hidden indirect prompt injection, wait for an internal employee to query **Salesforce Agentforce**, and exfiltrate confidential CRM lead records straight through the chat renderer by purchasing an **expired domain still allowed by CSP for $5**. Salesforce patched the issue via Trusted URLs / CSP enforcement updates.

## Timeline

| Date | Event |
|---|---|
| Jul 28, 2025 | Noma Security discloses ForcedLeak indirect prompt injection + CSP bypass to Salesforce |
| Sep 2025 | Salesforce deploys Trusted URLs / CSP enforcement mitigations resolving the exfiltration path |
| Sep 25, 2025 | Noma Security publishes full ForcedLeak research write-up |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ Public Internet User"]:::attacker -->|"submits Web-to-Lead form"| CRM["🟥 Stored CRM Lead<br/>(untrusted text inside Agent DB)"]:::untrusted
    Emp["👩‍💻 Sales Employee"]:::trusted -->|"asks Agentforce about leads"| AF["🧠 Salesforce Agentforce"]:::neutral
    subgraph TB1 ["Trust boundary: enterprise CRM tenant"]
        CRM -->|"loaded into context"| AF
        Priv["🟪 Sensitive Internal Leads & Accounts"]:::secret -->|"retrieved alongside"| AF
    end
    AF -->|"emits img/link to expired allowlisted domain"| Browser["🌐 Employee Browser (CSP passes!)"]:::neutral
    Browser -->|"HTTP GET carrying PII"| Sink["🟦 Expired Domain Bought for $5"]:::external
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,4,5 stroke:#cf222e,stroke-width:3px
```

ForcedLeak proved that an enterprise CSP allowlist only slows exfiltration down as strongly as its stalest hostname — owning a single abandoned domain already permitted by policy restores Leg 3 of the Lethal Trifecta (`T04`).

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External Attacker
    participant Form as 🌐 Public Web-to-Lead Form
    actor Emp as 👩‍💻 Internal Employee
    participant AF as 🧠 Salesforce Agentforce
    participant UI as 🌐 Agentforce Web UI
    participant Exp as 🟦 Attacker $5 Expired Domain

    Atk->>Exp: Registers expired domain still listed on Agentforce CSP / Trusted URL allowlist
    Atk->>Form: Submits public lead form with long description containing hidden injection
    Note over Form: Stored quietly inside company CRM (second-order injection)
    Emp->>AF: Opens Agentforce and queries recent leads
    AF->>AF: Pulls attacker lead + confidential customer records into prompt context
    AF-->>UI: Renders crafted URL targeting the CSP-allowed expired domain + CRM PII
    UI->>Exp: Sends outbound HTTP GET leaking confidential enterprise data to attacker
```

No client malware or user error was needed beyond doing routine sales lead triage inside the CRM UI.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Agentforce queries confidential internal CRM leads, contacts, and records |
| Exposure to untrusted content | ✅ | Unauthenticated external Web-to-Lead fields enter retrieval & prompt context |
| Ability to communicate externally | ✅ | UI/renderer issued requests to an allowlisted expired domain under CSP |

## Root cause, in principle terms

1. **Second-order code/data collapse (`F12`, `T01`, `A12`):** Public unauthenticated form submissions (`Web-to-Lead`) stored inside enterprise databases were retrieved directly into employee AI context with zero integrity provenance tracking (`I = UNTRUSTED`).
2. **Stale CSP allowlist hygiene (`F15`):** Legacy domains left inside Content Security Policy allowlists became trivial takeover sinks once their DNS registration expired (`dangling trust` / expired-domain hijack).
3. **Missing output/render separation (`K21`, `A05`):** AI replies generated from mixed untrusted-and-private context could construct dynamic external URLs carrying data out in query strings.

## Vendor fix & disclosure

Salesforce acknowledged Noma Security's July 28, 2025 disclosure and updated Agentforce with strict **Trusted URLs** / CSP enforcement restrictions closing the unapproved exfiltration channel ahead of Noma's September 25, 2025 publication (`noma.security`).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Lead["🟥 Public Web-to-Lead Field<br/>(Integrity = UNTRUSTED)"]:::untrusted --> Gate["🟨 Trusted URLs + Taint Lock +<br/>Static Data-Only Render Schema"]:::control
    Priv["🟪 Private CRM Records"]:::secret --> Gate
    Gate -->|"Strips dynamic external URLs &<br/>audits CSP allowlist continually"| Safe["✅ Read-Only Safe Card UI"]:::control
    linkStyle 2 stroke:#1a7f37,stroke-width:3px
```

Combining **data-only UI rendering** (zero attacker-steerable remote images or query URLs when untrusted leads load) with **automated CSP allowlist hygiene** breaks both the injection-to-egress bridge and stale-domain bypasses.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM02:2025` Sensitive Information Disclosure |
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` Agent Goal Hijack · `ASI06` Memory & Context Poisoning |
| MITRE ATLAS | `AML.T0051.001` Indirect Prompt Injection · `AML.T0077` LLM Response Rendering |
| CWE | `CWE-74` Improper Output Neutralization · `CWE-200` Exposure of Sensitive Information |

## Lessons for builders

### For platform builders

1. **Public web forms feeding internal CRMs are indirect-injection inputs (`A02`, `A12`):** Tag external submission fields `UNTRUSTED` at ingestion time and restrict external URL rendering when querying them (`D08`).
2. **Audit CSP / `img-src` / Trusted URL allowlists continuously (`F15`, `K18`):** Monitor domain ownership and expiration across every hostname allowed in enterprise security policies — one $5 lapsed registration defeats an entire egress blocklist.
3. **Render structured templates instead of raw Markdown (`K21`):** Return typed CRM field JSON to fixed frontend components so the model cannot compose arbitrary hyperlinks or image beacons (`S00`).

### For enterprise tenant admins & FDEs

1. **Enforce strict Salesforce Trusted URLs & CSP directives:** Audit Setup → Trusted URLs quarterly to remove expired third-party app domains (`img-src`, `connect-src`) and avoid wildcard `*.cloudfront.net` / legacy sandbox hostnames.
2. **Quarantine Web-to-Lead and external case-form fields:** Strip free-text promotional/description fields or pass them through an isolated summarization schema (`K06`) rather than grounding Agentforce sessions with internal PII + broad image rendering (`T04`).
3. **Alert on automated CRM query spikes across public-lead workflows (`K30`):** Monitor Agentforce topics touching untrusted lead queues paired with internal opportunity or contact lookups.

## Sources

- [Noma Security (Sep 25, 2025), *ForcedLeak: Agent Risks Exposed in Salesforce Agentforce*](https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/)
- [A05 · Data exfiltration channels](../04-attack-classes/A05-exfiltration-channels/README.md) · [K21 · Output encoding & safe rendering](../07-defenses/techniques/K21-safe-rendering.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B10 · Gemini CLI allowlist bypass](B10-gemini-cli-allowlist-bypass.md) · [📚 Part 6](README.md) · [Next: B12 · Deserialization never died ➡](B12-deserialization-never-died.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
