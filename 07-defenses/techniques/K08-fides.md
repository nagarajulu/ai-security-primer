<!-- asp:meta id=K08 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# FIDES — information-flow control for agents

> **ASP-K08** · 🔴 301 · Family: information-flow control · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

In classic operating systems (`F17`), **Information-Flow Control (`IFC`)** tracks **confidentiality** (who may see this) and **integrity** (who wrote this) across every variable automatically. **FIDES** brings formal lattice IFC directly to planner-driven AI agents: attaching security labels to context items and variables, applying **selective hiding** so high-secrecy data cannot flow down into low-integrity contexts, and checking label compatibility deterministically at every tool call.

## The picture

```mermaid
flowchart LR
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Priv["🟪 Data Item A<br/>(C=SECRET, I=TRUSTED)"]:::secret --> Lattice["🟨 FIDES Label Lattice &<br/>Selective Hiding Engine"]:::control
    Web["🟥 Data Item B<br/>(C=PUBLIC, I=UNTRUSTED)"]:::untrusted --> Lattice
    Lattice -->|"Secrets hidden from untrusted<br/>branches / sinks blocked"| Tool["🟨 Tool Sink Check<br/>Labels Compatible?"]:::control
    Tool -->|"Only compliant flows pass"| Safe["🟩 Safe Verified Action"]:::trusted
    linkStyle 2,3 stroke:#1a7f37,stroke-width:2px
```

FIDES formalizes agent data handling using confidentiality/integrity lattices and selective variable hiding so sensitive records neither mix blindly into untrusted contexts nor steer unendorsed sinks.

## How it works

### Key primitives inside FIDES (`arXiv:2505.23643`)

1. **Dual Lattice Labels (`Denning 1976`, `F17`):** Every tool input, intermediate value, memory slot, and planner state carries explicit `(Confidentiality, Integrity)` lattice labels.
2. **Dynamic Label Propagation:** Combining two items joins confidentiality upward (`PUBLIC ⊔ SECRET = SECRET`) and integrity downward (`TRUSTED ⊓ UNTRUSTED = UNTRUSTED`) deterministically in the runtime — never trusting the LLM to preserve tags.
3. **Selective Hiding & Policy Enforcement:** Rather than failing an entire multi-step task when mixed inputs exist, FIDES can selectively **hide confidential tokens/variables** behind opaque handles from reasoning steps that only process untrusted data, restoring values strictly for authorized sinks (`K19`).
4. **Endorsement / Declassification Boundaries:** Explicit policy gates check whether a planner action violates Bell-LaPadula (`no secret write-down`) or Biba (no untrusted action escalation) before executing external requests.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Direct data exfiltration paths (`A05`: copying `C=SECRET` state into external posts or untrusted URLs) | Pre-existing CWEs inside allowed tool adapters (`A09`) or deliberately permissive user-approved policies |
| Integrity-driven escalation (`A02`: `I=UNTRUSTED` external prose steering privileged writes without endorsement) | **Typed/enum branch coercion & implicit channels:** a Quarantined extractor returning `bool`/`enum` from untrusted docs still steers planner control branches, alongside residual timing/control-flow channels (`shared with K07`) |

## Costs & trade-offs

- **Requires explicit labeling & non-bypassable branching rules:** Builders must annotate which MCP tools/databases return `SECRET` vs `UNTRUSTED` data accurately (false `PUBLIC`/`VERIFIED` labels undermine containment) and keep branching decisions in reactive planners independent of untrusted booleans/enums when executing privileged sinks.
- **Research maturity:** Available as an open research framework (`github.com/microsoft/fides`); lighter-weight session-level taint tracking (`K13`) captures most of the value for straightforward production apps (`Lab L04`).

## Where it comes from

- **Primary paper:** Manuel Costa, Boris Köpf, Aashish Kolluri, Andrew Paverd, Mark Russinovich, Ahmed Salem, Shruti Tople, Lukas Wutschitz, Santiago Zanella-Béguelin (Microsoft), *"Securing AI Agents with Information-Flow Control"*, `arXiv:2505.23643`, May 2025 (`https://arxiv.org/abs/2505.23643`) · Open-source code: `https://github.com/microsoft/fides`.
- **Classic theoretical basis:** Dorothy E. Denning (1976), *A Lattice Model of Secure Information Flow* (`doi:10.1145/360051.360056`).

## Related techniques

- [F17 · Information-flow control, made intuitive](../../01-security-fundamentals/F17-information-flow-control.md)
- [D03 · Capability & IFC agents](../patterns/D03-capability-ifc-agents.md) · [K07 · CaMeL](K07-camel.md) · [K13 · Taint tracking](K13-taint-tracking.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K07 · CaMeL](K07-camel.md) · [📚 Part 7B](README.md) · [Next: K09 · Progent — programmable privilege control ➡](K09-progent.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
