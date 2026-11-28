<!-- asp:meta id=B01 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# EchoLeak — zero-click exfiltration from an enterprise copilot

> **ASP-B01** · 🟡 201 · Year: 2025 · Evidence: 🟧 CVE / vendor-confirmed · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [code/data separation](../01-security-fundamentals/F12-injection-family-tree.md) · [information-flow control](../01-security-fundamentals/F17-information-flow-control.md) · [egress control](../01-security-fundamentals/F15-web-platform-security.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed vulnerability worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

`CVE-2025-32711` (**EchoLeak**, CVSS 9.3 MS CNA / 7.5 NVD) was a zero-click indirect prompt-injection vulnerability in **Microsoft 365 Copilot**: a single inbound email could silently hijack an employee's later Copilot session, gather sensitive organizational context, and exfiltrate it through an allow-listed Microsoft proxy URL inside a rendered Markdown image. Microsoft patched the vulnerability server-side in June 2025 with no customer action required.

## Timeline

| Date | Event |
|---|---|
| Early 2025 | Aim Labs researches and privately reports zero-click exfiltration chain ("LLM scope violation") to Microsoft (MSRC) |
| Jun 11, 2025 | Microsoft releases server-side fix in the June 2025 Patch Tuesday cycle and NVD publishes `CVE-2025-32711` |
| Sep 6, 2025 | Detailed academic case-study analysis published (`arXiv:2509.10540`) |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ External sender"]:::attacker -->|"sends email"| Mail["🟥 Inbound email<br/>(untrusted text in RAG corpus)"]:::untrusted
    User["👩‍💻 Employee"]:::trusted -->|"asks work question"| Cop["🧠 M365 Copilot + RAG"]:::neutral
    subgraph TB1 ["Trust boundary: tenant M365 boundary"]
        Mail -->|"retrieved as context"| Cop
        Graph["🟪 Internal files, emails, Teams"]:::secret -->|"retrieved as context"| Cop
    end
    Cop -->|"renders Markdown output"| Client["🌐 User browser / client"]:::neutral
    Client -->|"fetches allow-listed proxy URL"| Proxy["🟦 Allow-listed MS proxy<br/>(CSP permitted)"]:::external
    Proxy -->|"redirects / forwards request"| Atk
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,6 stroke:#cf222e,stroke-width:3px
```

Because Copilot's retrieval layer merges external inbound emails into the same prompt context as confidential internal Microsoft Graph documents and renders Markdown URLs in the client, untrusted data crosses straight into privileged retrieval and egress.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External attacker
    participant Mail as 📬 Victim mailbox / RAG
    actor User as 🟩 Employee
    participant Cop as 🧠 M365 Copilot
    participant Client as 🌐 Copilot UI
    participant Proxy as 🟦 Allow-listed proxy domain

    Atk->>Mail: Sends ordinary-looking email carrying hidden instructions
    Note over Mail: Phrased to evade the XPIA injection classifier
    User->>Cop: Asks an unrelated work question
    Cop->>Mail: RAG retrieves attacker email alongside internal docs
    Note over Cop: Attacker instructions run inside privileged context
    Cop->>Cop: Gathers sensitive tenant context
    Cop-->>Client: Emits reference-style Markdown image encoding stolen text
    Note over Client: Reference syntax evades standard Markdown link redaction
    Client->>Proxy: Auto-fetches image URL (zero clicks required)
    Proxy->>Atk: Outbound request delivers sensitive data to attacker
```

Chaining four bypasses — classifier evasion, RAG scope mixing, reference-style Markdown redaction evasion, and an allow-listed proxy domain under Content Security Policy — turned one unread-intent email into silent zero-click data exfiltration.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Copilot retrieves confidential organizational files, emails, and Teams context |
| Exposure to untrusted content | ✅ | External emails stored in the mailbox enter RAG retrieval |
| Ability to communicate externally | ✅ | Auto-fetched image URLs routed through an allow-listed Microsoft service domain bypass strict external CSP |

## Root cause, in principle terms

EchoLeak demonstrated three classic violations working together inside an agentic RAG system:

1. **Code/data separation (`F12`, `T01`):** External email text entered the exact same token window as instructions. Phrasing instructions as guidance for an "ordinary recipient" bypassed the probabilistic XPIA classifier (`T02`).
2. **Information-flow control (`F17`, `T04`):** No confidentiality/integrity label prevented low-integrity external emails from mixing with high-confidentiality internal data in the same session and driving outbound URL rendering.
3. **Complete mediation & egress control (`F11`, `F15`):** Link redaction stripped direct inline Markdown links (`[text](https://...)`) yet missed reference-style syntax (`[ref]: https://...`), while CSP permitted image fetches to an allow-listed Microsoft proxy domain capable of reaching attacker-controlled endpoints.

## Vendor fix & disclosure

Microsoft assigned `CVE-2025-32711` (classified as AI command injection / sensitive information disclosure over a network, MS CNA CVSS **9.3**, NVD CVSS **7.5**) and deployed server-side mitigations across M365 Copilot in the June 2025 Patch Tuesday release, requiring no tenant admin action.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Mail["🟥 External email<br/>(Integrity = UNTRUSTED)"]:::untrusted --> Gate["🟨 Taint & Render Gate"]:::control
    Priv["🟪 Internal context<br/>(Confidentiality = SECRET)"]:::secret --> Gate
    Gate -->|"Untrusted + Secret present:<br/>strip ALL dynamic URLs & images"| Cop["🧠 Copilot UI"]:::neutral
    Cop -. "Image fetch / proxy relay BLOCKED" .-> Safe["✅ Data stays inside tenant"]:::control
    linkStyle 2,3 stroke:#1a7f37,stroke-width:3px
```

Enforcing deterministic information-flow rules and completely disabling or strictly rewriting dynamic Markdown image and proxy URL rendering whenever untrusted external data mixes with private context stops zero-click exfiltration regardless of prompt phrasing or classifier bypasses.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM02:2025` Sensitive Information Disclosure · `LLM05:2025` Improper Output Handling |
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` Agent Goal Hijack |
| MITRE ATLAS | `AML.T0051.001` Indirect Prompt Injection · `AML.T0077` LLM Response Rendering |
| CWE | `CWE-74` Improper Neutralization of Special Elements in Output Used by a Downstream Component |

## Lessons for builders

### For platform builders

1. **Never treat a classifier as your exfiltration wall:** Attackers can phrase indirect injections to evade XPIA filters; enforce egress rules deterministically after generation (`T02`).
2. **Audit every Markdown / HTML syntax variant:** Attackers evade naive inline Markdown filters (`![alt](https://...)`) using reference-style links, autolinks, and HTML tags (`K21`, practiced in [Lab L03](../labs/L03-markdown-image-exfil/README.md)).
3. **Inspect allow-listed proxies under CSP:** Permitting `*.yourprovider.com` in image CSP is unsafe if any subdomain hosts a user-programmable proxy or redirector (`A05`).

### For enterprise tenant admins & FDEs

1. **Enable Microsoft 365 Restricted SharePoint Search:** Limit Copilot grounding to vetted SharePoint sites rather than org-wide permissive "Everyone except external users" folders until site permissions are remediated (`D08`).
2. **Enforce Microsoft Purview DLP & sensitivity labels:** Block external forwarding and unapproved automated link-unfurling on labeled sensitive documents ingested into tenant search.
3. **Audit guest sharing and external mail/Teams ingestion:** Separate external untrusted partner channels from high-sensitivity tenant workspaces before turning on autonomous summarization (`T04`).

## Sources

- [MSRC Security Update Guide — CVE-2025-32711](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711)
- [EchoLeak Technical Case-Study Paper (`arXiv:2509.10540`, Sep 2025)](https://arxiv.org/abs/2509.10540)
- [Aim Labs — EchoLeak disclosure post (Aim Security)](https://www.aim.security/lp/aim-labs-echoleak-blogpost)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M06 · Robustness & privacy defenses (overview)](../05-classic-ml-attacks/M06-robustness-privacy-defenses.md) · [📚 Part 6](README.md) · [Next: B02 · GitHub MCP toxic agent flow ➡](B02-github-mcp-toxic-flow.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
