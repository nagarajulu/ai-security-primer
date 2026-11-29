<!-- asp:meta id=D03 level=301 status=draft last_reviewed=2026-11 template=technique -->
# Capability & information-flow-based agents

> **ASP-D03** · 🔴 301 · Family: architecture + IFC · Maturity: 🧪 research · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

Even when a planner creates its workflow upfront (`D02`), security breaks if untrusted data extracted from an external document (`recipient_email`) flows unchecked into a sensitive tool call (`send_email(to=recipient_email, body=secret)`). **Capability & Information-Flow-Based Agents** — exemplified by **CaMeL (`K07`)** and **FIDES (`K08`)** — track **every value's origin, readers, confidentiality, and integrity tags** inside a deterministic runtime interpreter outside the LLM, blocking unsafe argument and egress flows right before execution.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Task["🟩 Trusted User Prompt"]:::trusted --> Planner["🧠 Privileged Planner<br/>Emits plan without seeing untrusted data"]:::control
    Planner --> Interp["🟨 Capability & IFC Runtime<br/>Propagates provenance & C/I labels"]:::control
    Web["🟥 Untrusted Email"]:::untrusted -->|"Quarantined LLM extracts<br/>(C=PUBLIC, I=UNTRUSTED)"| Interp
    Priv["🟪 Private File<br/>(C=SECRET, I=TRUSTED)"]:::secret --> Interp
    Interp -->|"Check value tags BEFORE sink"| Gate{"🟨 Allows flow to egress<br/>if I=UNTRUSTED or C=SECRET?"}:::control
    Gate -->|"Denied unless explicit policy grant"| Safe["🛡️ Blocked / Safe Tool Only"]:::trusted
    linkStyle 4,5 stroke:#1a7f37,stroke-width:2px
```

Tracking per-value capabilities and confidentiality/integrity labels deterministically outside the LLM prevents extracted untrusted fields from steering sink arguments or leaking confidential values onward (`Lab L18`).

## How it works

### Two complementary research designs

1. **CaMeL — Capabilities for Machine Learning (`arXiv:2503.18813`):**
   - A **Privileged LLM** translates the user's trusted prompt into a **restricted Python execution plan** upfront.
   - A tool-less **Quarantined LLM** extracts structured values from untrusted documents.
   - CaMeL's custom Python AST interpreter attaches **capabilities** (`sources` + `permitted readers`) to every variable and evaluates deterministic security rules right before each tool call (`send_email`, `write_file`).
2. **FIDES — Information-Flow Control for Agents (`arXiv:2505.23643`):**
   - Attaches Denning-style **(Confidentiality, Integrity)** lattice labels (`F17`) directly onto planner messages, tool inputs, and runtime values.
   - Applies **selective hiding primitives** so high-secrecy values stay shielded from untrusted branches while denying low-integrity action escalation (`Biba`) or high-secrecy leakage (`Bell-LaPadula`).

### Honest boundary: data flow vs. control-flow side channels

As **CaMeL (§6.4 *"when data flow becomes control flow"* & §7 *"Side Channels Can Be a Problem"*)** states clearly, data-flow capability tracking alone misses branching side channels (`if secret_char == "a": fetch("alpha")`). CaMeL's **STRICT mode** propagates dependencies from conditionals into runtime tags too, though timing and residual covert channels remain active research problems.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Control-flow prompt injections (`A02`) and argument laundering (`send_email(to=untrusted_extracted_addr, body=secret)`) | **Implicit control-flow / timing side channels** unless STRICT control-flow propagation is enabled (`CaMeL §7`) |
| Multi-step data/secret leakage across untrusted sources in `AgentDojo` workflows | Classic CWE vulnerabilities inside tool binaries (`A09`) or deliberately permissive user-approved policies (`D06`) |

## Costs & trade-offs & production reality

- **Expressiveness & runtime complexity:** Replacing simple ReAct JSON loops (`P05`) with custom Python/capability interpreters (`CaMeL`) or dynamic lattice tracking (`FIDES`) requires nontrivial harness engineering compared to session-level taint flags (`K13`), and rigid upfront plans struggle when legitimate multi-step lookups need dynamic error recovery without re-exposing the planner to tainted content (`K07`).
- **Over-tainting lockouts vs. controlled declassification:** Naively propagating monotonic labels across a whole session without **sub-task taint scoping, structured draft-only downgrades (`S01`), typed endorsement (`F17`), or content-bound human declassification (`D06`)** locks out every multi-turn session (`see D04, K13, K14`).

## Where it comes from

- **CaMeL:** Debenedetti et al. (Google, Google DeepMind, ETH Zurich), *"Defeating Prompt Injections by Design"*, `arXiv:2503.18813`, Mar 2025 (v2 Jun 2025, `https://arxiv.org/abs/2503.18813`).
- **FIDES:** Costa et al. (Microsoft), *"Securing AI Agents with Information-Flow Control"*, `arXiv:2505.23643`, May 2025 (`https://arxiv.org/abs/2505.23643`) · code: `https://github.com/microsoft/fides`.
- **Classic root:** Dorothy E. Denning (1976), *A Lattice Model of Secure Information Flow* (`doi:10.1145/360051.360056`).

## Related techniques

- [K07 · CaMeL](../techniques/K07-camel.md) · [K08 · FIDES](../techniques/K08-fides.md) · [K13 · Taint tracking & session labels](../techniques/K13-taint-tracking.md)
- [F17 · Information-flow control, made intuitive](../../01-security-fundamentals/F17-information-flow-control.md) · [Lab L18 · Build a mini-CaMeL](../../labs/L18-build-mini-camel/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D02 · Design patterns for injection-resistant agents](D02-injection-resistant-patterns.md) · [📚 Part 7A](README.md) · [Next: D04 · Breaking the trifecta & applying the rule of two ➡](D04-breaking-the-trifecta.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
