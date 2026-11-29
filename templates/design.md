<!-- asp:meta id={{ID}} level={{LEVEL}} status=planned last_reviewed=never template=design -->
# {{TITLE}}

> **ASP-{{ID}}** · {{LEVEL_BADGE}} · Status: 🚧 Planned · Last reviewed: —

<!-- asp:planned-outline:start (delete this block once the page is written) -->
> [!NOTE]
> **Planned outline.** This page is a stub. Want to write it? See [CONTRIBUTING.md]({{ROOT}}CONTRIBUTING.md).
>
> - **Key lessons:** {{COVERS}}
> - **Diagrams:** {{DIAGRAMS}}
> - **Related:** {{LINKS}}
<!-- asp:planned-outline:end -->

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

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

## Hard edge cases & design trade-offs

1. <!-- Production edge cases, failure modes, and what-if variations -->

## Further reading

- <!-- Canonical links to relevant Part 6 breaches, Part 7 controls, and Break-and-Fix labs -->

---
[⬅ Back to {{PART_TITLE}}]({{PART_INDEX}}) · [🏠 Home]({{ROOT}}README.md)
