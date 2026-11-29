<!-- asp:meta id=K09 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Progent — programmable privilege control

> **ASP-K09** · 🔴 301 · Family: policy · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Even when an agent genuinely needs dozens of MCP tools across its lifetime, **a single user request ("Summarize PDF A") never needs write/delete/email privileges for that entire lifetime**. **Progent** lets builders attach **programmable, task-scoped privilege policies** at the tool boundary that dynamically narrow permissions as a task runs (**monotonic confinement**) and check tool calls deterministically using **formal/SMT constraint rules** before execution.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    Full["Initial Toolset<br/>read · search · email · bash · sql"] -->|"User task scopes policy DOWN"| Narrow["🟨 Progent Task-Scoped Policy<br/>(Monotonic: can shrink ONLY!)"]:::control
    Narrow -->|"Tool call + args checked<br/>via policy & SMT constraints"| Check{"Allows call?"}:::control
    Check -->|"Matches narrow rule"| Safe["🟩 Permitted Tool Call"]:::trusted
    Check -->|"Violates arg constraint or scope"| Block["🛡️ Denied Deterministically"]:::untrusted
    linkStyle 2 stroke:#1a7f37,stroke-width:2px
    linkStyle 3 stroke:#cf222e,stroke-width:3px
```

By scoping permitted tools and argument constraints strictly to the current user request and enforcing **monotonic confinement** (privileges can tighten during execution, never widen), Progent stops hijacked multi-step tool escalation deterministically.

## How it works

### Three core mechanisms inside Progent (`arXiv:2504.11703`)

1. **Programmable Tool Policies:** Fine-grained rules expressed in structured code/JSON schemas constrain not only *which tools* may run (`send_email`), but *exact parameter constraints* (`recipient endswith "@company.invalid"`, `path inside "/workspace/reports"`).
2. **Task-Driven Policy Synthesis + Human/Static Rules:** Policies can be pre-authored deterministically or synthesized specifically for the user's initial clean query *before* untrusted tool outputs enter context — pinning the task's ceiling from turn 0.
3. **Monotonic Confinement & Formal Checks:** An **SMT solver / policy verifier** evaluates tool predicates and ensures subsequent turns inside the session can **only narrow** privilege further (for example, once untrusted files are read, dropping outbound sinks) and **never expand privilege** back upward.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Confused-deputy scope creep (`A07`: read task hijacked into calling arbitrary `bash`, `delete`, or external recipients) | **Policy-synthesizer coercion & multi-step accumulation:** ambiguous or adversarially crafted initial prompts can coerce an LLM synthesizer into overly broad dynamic rules, while multi-step state accumulation across individually valid calls (`e.g. composing chunks or side-channel leaks`) slips past stateless predicates unless paired with `K13` |
| Argument constraint violations across email domains, paths, and SQL verbs (`A09`) | Flaws inside non-parameterized binary tools or client rendering bugs if responses output unsafe Markdown links without `K21` |

## Costs & trade-offs

- **Policy authoring / static vs. dynamic synthesis correctness:** Letting an LLM synthesize dynamic per-task rules from ambiguous natural-language prompts risks over-permissive rules or attacker coercion (`A01`); always author **static deterministic policies (`K14`, `D05`)** for high-risk sinks rather than trusting synthesized constraints alone.
- **Negligible runtime latency:** Checking policy predicates / SMT constraints at tool call boundaries adds milliseconds relative to LLM inference.

## Where it comes from

- **Primary paper:** Tianneng Shi, Jingxuan He, Zhun Wang, Hongwei Li, Linyu Wu, Wenbo Guo, Dawn Song (UC Berkeley et al.), *"Progent: Securing AI Agents with Privilege Control"* (`arXiv:2504.11703`, Apr 2025; v1 originally titled *"Progent: Programmable Privilege Control for LLM Agents"*), `https://arxiv.org/abs/2504.11703`.

## Related techniques

- [D05 · Least-privilege tool design](../patterns/D05-least-privilege-tool-design.md) · [K14 · Deterministic policy engines](K14-policy-engines.md) · [K15 · Argument guards](K15-argument-guards.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K08 · FIDES — information-flow control for agents](K08-fides.md) · [📚 Part 7B](README.md) · [Next: K10 · IsolateGPT — hub-and-spoke isolation ➡](K10-isolategpt.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
