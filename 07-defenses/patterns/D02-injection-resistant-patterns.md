<!-- asp:meta id=D02 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Design patterns for injection-resistant agents

> **ASP-D02** · 🟡 201 · Family: architecture · Maturity: 🔧 emerging · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

You defeat prompt injection **architecturally** whenever the component reading untrusted text **cannot decide or execute arbitrary subsequent tool calls**. Beurer-Kellner et al. (June 2025) codified **six composable design patterns** — from simple action selectors up to Dual LLM and Code-Then-Execute — that trade open-ended flexibility for provable control-flow integrity (`K06`, `K07`).

## The picture

```mermaid
flowchart TB
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    User["🟩 User Task"]:::trusted --> Plan["1 · Plan-Then-Execute /<br/>Code-Then-Execute Plan"]:::control
    Data["🟥 Untrusted Content"]:::untrusted --> Quar["2 · Quarantined LLM<br/>(data-parsing / Map-Reduce pattern · 0 tools)"]:::control
    Quar -->|"typed JSON / handles ONLY"| Exec["3 · Deterministic Executor<br/>Runs fixed plan without reprompting<br/>over untrusted instructions"]:::trusted
    Plan --> Exec
    linkStyle 2,3 stroke:#1a7f37,stroke-width:2px
```

Separating **planning** (which decides which tools run) and **untrusted data parsing** (inside a tool-less quarantined worker) keeps injected instructions in data from altering the agent's control flow.

## How it works

### The Six Injection-Resistant Agent Patterns (`arXiv:2506.08837`)

| Pattern | How control flow is constrained | Best fit | Main trade-off |
|---|---|---|---|
| **1 · Action-Selector** | Model maps user prompt into a tiny fixed menu of pre-approved tool actions (no feedback loop back from untrusted results) | Customer-support routing, FAQ triggers | Zero open-ended multi-step reasoning over returned data |
| **2 · Plan-Then-Execute** | Before touching untrusted sources, planner emits a fixed sequence of tool calls; subsequent tool outputs can fill data args *or* answer text, never inject new tool steps | Fixed workflows (`fetch invoice → format CSV`) | Cannot adapt plan dynamically if an unexpected sub-task arises mid-run |
| **3 · LLM Map-Reduce (`Quarantined LLM pattern`)** | Each untrusted item (`email_1..N`) is extracted/summarized independently inside a tool-less **Quarantined LLM (data-parsing pattern)** feeding deterministic **Reduce** code | Summarizing search results, email threads, PR lists (`S00`) | One poisoned item cannot hijack cross-item tools, though poisoned prose can still mislead the summary text |
| **4 · Dual LLM (`K06`)** | Strictly a **two-model architecture**: a **Privileged LLM** (holds tools, never reads untrusted raw text) coordinates a **Quarantined LLM** (no tools, returns opaque `$VAR` memory references) | Assistant workflows passing untrusted blobs into known tools | Needs careful variable-substitution hygiene so raw values don't bypass downstream guards |
| **5 · Code-Then-Execute (`CaMeL`, `K07`)** | Privileged planner generates a formal program in Python-like code; runtime executes statements, calling a Quarantined LLM solely for typed string extraction | Rich conditional logic & loops over untrusted data | Higher engineering complexity; control-flow branches can still leak bits unless STRICT mode tracks dependencies |
| **6 · Context Minimization** | Prompt strips earlier untrusted turns or intermediate tool blobs immediately after extracting structured answers before continuing user chat | Multi-turn chatbots combining web search + user memory | Discards conversational nuance that wasn't captured in extracted structure |

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Control-flow hijacking (`A02`): untrusted emails or webpages forcing new tool invocations (`send_email`, `bash`, `write_file`) | Misleading textual claims inside a legitimately returned summary (`PoisonedRAG` false answer, `A12`) |
| Arbitrary cross-tool pivots when reading external sources (`B02`, `B04`) | Direct tool-implementation vulnerabilities (`CWE-22`, `CWE-918` SSRF in allowed parameters, `A09`) unless paired with `K15` |

## Costs & trade-offs

- **Pattern choice matches complexity:** Most patterns here (`1–3` Action-Selector, Plan-Then-Execute, LLM Map-Reduce, and [`K06`](../techniques/K06-dual-llm.md) Dual LLM) are emerging and deployable in production harnesses today for bounded workflows, whereas full `CaMeL` (`Pattern 5`) remains research-grade — do not build a custom `CaMeL` interpreter when an Action-Selector or Map-Reduce solves the product in 50 lines of Python!
- **Monotonic lockouts vs. declassification (`F17`, `T04`):** Separating plans and quarantined text avoids taint lockouts for structured workflows, yet ambiguous multi-turn user threads (`summarize external vendor PDF then draft internal RFC`) still need explicit human endorsement/declassification transitions (`D06`) or per-task fresh sessions (`K13`).
- **LLM cost & latency:** Dual LLM and Map-Reduce increase model calls (`Map` per document), though smaller/faster quarantined models keep cost and latency low.

## Where it comes from

- **Primary paper:** Luca Beurer-Kellner, Beat Buesser, Ana-Maria Creţu, Edoardo Debenedetti, Daniel Dobos, Daniel Fabian, Marc Fischer, David Froelicher, Kathrin Grosse, Daniel Naeff, Ezinwanne Ozoani, Andrew Paverd, et al., *"Design Patterns for Securing LLM Agents against Prompt Injections"*, `arXiv:2506.08837`, Jun 2025 (`https://arxiv.org/abs/2506.08837`).
- **Dual LLM origin:** Simon Willison, *"The Dual LLM pattern for building AI assistants that can resist prompt injection"*, Apr 25, 2023.

## Related techniques

- [K06 · Dual LLM pattern](../techniques/K06-dual-llm.md) · [K07 · CaMeL](../techniques/K07-camel.md)
- [D03 · Capability & information-flow-based agents](D03-capability-ifc-agents.md) · [D04 · Rule of Two](D04-breaking-the-trifecta.md)
- [Lab L17 · Build a dual-LLM agent](../../labs/L17-build-dual-llm/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D01 · The defense-in-depth stack for AI systems](D01-defense-in-depth-stack.md) · [📚 Part 7A](README.md) · [Next: D03 · Capability & information-flow-based agents ➡](D03-capability-ifc-agents.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
