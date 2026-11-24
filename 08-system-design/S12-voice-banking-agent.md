<!-- asp:meta id=S12 level=301 status=planned last_reviewed=never template=design -->
# Design a voice banking agent

> **ASP-S12** · 🔴 301 · Status: 🚧 Planned · Last reviewed: —

<!-- asp:planned-outline:start (delete this block once the page is written) -->
> [!NOTE]
> **Planned outline.** This page is a stub. Want to write it? See [CONTRIBUTING.md](../CONTRIBUTING.md).
>
> - **Key lessons:** impersonation, step-up authentication, liability
> - **Diagrams:** naive · hardened
> - **Related:** A20, F07
<!-- asp:planned-outline:end -->

> Work through it yourself first, using the [design review method](../00-start-here/004-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

<!-- Functional requirements; what the system must read, do, and reach. -->

## Step 2 · Assets & data

| Asset | Confidentiality | Integrity |
|---|---|---|
|  |  |  |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    User --> Agent --> Tools
```

## Step 4 · Threat model

| # | Threat | STRIDE | Trifecta legs | Impact | Likelihood |
|---|---|---|---|---|---|
| 1 |  |  |  |  |  |

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    User --> Agent --> Gate["Policy gate"] --> Tools
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
|  |  |  |

## Step 6 · Residual risk & trade-offs

<!-- What remains, why it's acceptable, how it's monitored. -->

</details>

## Interviewer follow-ups

1. <!-- follow-up question -->

---
[⬅ Back to Part 8](README.md) · [🏠 Home](../README.md)
