<!-- asp:meta id=A08 level=201 status=planned last_reviewed=never template=attack -->
# Tool poisoning, shadowing & rug pulls

> **ASP-A08** · 🟡 201 · Status: 🚧 Planned · Last reviewed: —
>
> 🔁 **Classic analog:** malicious plugin; bait-and-switch · 🏷️ **Framework IDs:** ASI04, MCP Top 10

<!-- asp:planned-outline:start (delete this block once the page is written) -->
> [!NOTE]
> **Planned outline.** This page is a stub. Want to write it? See [CONTRIBUTING.md](../../CONTRIBUTING.md).
>
> - **Covers:** poisoned tool descriptions, cross-server shadowing, post-approval definition changes
> - **Diagrams:** what the user sees vs what the model sees
> - **Related:** B03, L05, L06
<!-- asp:planned-outline:end -->

## TL;DR

<!-- Three lines: what the attacker does, what they get, the one control that matters most. -->

## 🔁 Classic analog

<!-- Which classic vulnerability is this a re-run of? Link back to Part 1. -->

## How it works

<!-- Trust-boundary DFD + attack sequence diagram. -->

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant Sys as AI system
    Atk->>Sys: Attack step
```

## Variants

| Variant | What changes | Example (defanged) |
|---|---|---|
|  |  |  |

## Real incidents

<!-- Link to Part 6 breach anatomies and incident-atlas rows. Include evidence badges. -->

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| Model / prompt |  |  |  |
| Harness / tools |  |  |  |
| Identity |  |  |  |
| Sandbox / egress |  |  |  |
| Human |  |  |  |
| Monitoring |  |  |  |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) |  |
| OWASP Top 10 for Agentic Applications |  |
| MITRE ATLAS |  |
| NIST AI 100-2 |  |

## 🧪 Practice

<!-- Link to the Break-and-Fix lab(s) and any external labs. -->

## ✅ Check yourself

<details><summary>Question 1</summary>

Answer.

</details>

## Sources

<!-- Primary sources first. Every link must be opened and checked by a human. -->

---
[⬅ Back to Part 4](../README.md) · [🏠 Home](../../README.md)
