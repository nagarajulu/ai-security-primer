<!-- asp:meta id=B01 level=201 status=planned last_reviewed=never template=breach -->
# EchoLeak — zero-click exfiltration from an enterprise copilot

> **ASP-B01** · 🟡 201 · Year: 2025 · Evidence: ⬜ (to be assigned) · Status: 🚧 Planned · Last reviewed: —
>
> 🧱 **Principle re-taught:** code/data collapse · information-flow control · egress control

<!-- asp:planned-outline:start (delete this block once the page is written) -->
> [!NOTE]
> **Planned outline.** This page is a stub. Want to write it? See [CONTRIBUTING.md](../CONTRIBUTING.md).
>
> - **Covers:** CVE-2025-32711, Microsoft 365 Copilot
> - **Diagrams:** context · attack sequence · fixed architecture
> - **Related:** A02, A05, A12
<!-- asp:planned-outline:end -->

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed issue worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

<!-- Three lines: what happened, why, and the one control that would have broken the chain. -->

## Timeline

| Date | Event |
|---|---|
|  | Reported to vendor |
|  | Fix released |
|  | Public disclosure |

## 1 · System context

<!-- Trust-boundary diagram of the system as it was. -->

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    U["User"]:::trusted --> S["System"]
    X["Untrusted input"]:::untrusted --> S
```

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant Sys as System
    Atk->>Sys: Step 1
```

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ / ❌ |  |
| Exposure to untrusted content | ✅ / ❌ |  |
| Ability to communicate externally | ✅ / ❌ |  |

## Root cause, in principle terms

<!-- Which classic principle was violated? Link to Part 1. Avoid blaming people. -->

## Vendor fix & disclosure

<!-- What the vendor changed, and when. Link the advisory / CVE / GHSA. -->

## 3 · The control that breaks the chain

<!-- Fixed-architecture diagram with the control highlighted (amber). -->

```mermaid
flowchart LR
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    A["Step"] --> C["Control"]:::control --> B["Blocked"]
```

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) |  |
| OWASP Top 10 for Agentic Applications |  |
| MITRE ATLAS |  |
| CWE |  |

## Lessons for builders

1. <!-- lesson -->

## Sources

<!-- Primary sources first: vendor advisory, CVE/GHSA record, researcher write-up. Every link checked by a human. -->

---
[⬅ Back to Part 6](README.md) · [🏠 Home](../README.md)
