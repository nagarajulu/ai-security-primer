<!-- asp:meta id=K13 level=201 status=planned last_reviewed=never template=technique -->
# Taint tracking & session labels

> **ASP-K13** · 🟡 201 · Family: information-flow control · Maturity: (🧪 research · 🔧 emerging · ✅ production) · Status: 🚧 Planned · Last reviewed: —

<!-- asp:planned-outline:start (delete this block once the page is written) -->
> [!NOTE]
> **Planned outline.** This page is a stub. Want to write it? See [CONTRIBUTING.md](../../CONTRIBUTING.md).
>
> - **Covers:** propagating trust labels through a session to gate sinks
> - **Diagrams:** session label state machine
> - **Related:** F17, L04
<!-- asp:planned-outline:end -->

## The intuition

<!-- One paragraph a newcomer can follow. -->

## The picture

```mermaid
flowchart LR
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    In["Input"] --> T["Technique"]:::control --> Out["Outcome"]
```

## How it works

<!-- Mechanism. Pseudo-code where it helps. -->

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
|  |  |

## Costs & trade-offs

<!-- Latency, utility loss, false positives, engineering effort. -->

## Where it comes from

<!-- Paper(s) and reference implementations. Several, not one. Verified citations only. -->

## Related techniques

<!-- Links to other K pages and D pattern pages. -->

---
[⬅ Back to Part 7B](README.md) · [🏠 Home](../../README.md)
