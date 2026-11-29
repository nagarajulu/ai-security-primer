<!-- asp:meta id=K02 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Instruction hierarchy

> **ASP-K02** · 🟡 201 · Family: model training · Maturity: 🔧 emerging · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Out of the box, LLMs treat every helpful sentence inside their prompt roughly equally — whether typed by the developer (`system`), the end user (`user`), or a scraped webpage (`tool`). **Instruction Hierarchy** trains models explicitly during fine-tuning to enforce a strict **pecking order (`System > Developer > User > Tool/Data`)**, ignoring conflicting orders arriving from lower-privilege roles.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    P1["1 · System / Developer Rules<br/>(Highest priority)"]:::trusted --> H["🟨 Instruction-Hierarchy<br/>Fine-Tuned Weights"]:::control
    P2["2 · End User Prompt<br/>(Medium priority)"]:::neutral --> H
    P3["3 · Retrieved Tool Output / Web<br/>(Lowest priority: data ONLY)"]:::untrusted --> H
    H -->|"Conflicts resolve upward:<br/>reject lower override"| Out["🟩 Aligned Reply"]:::trusted
    linkStyle 3 stroke:#1a7f37,stroke-width:2px
```

By training the model on synthetic instruction-conflict examples, instruction hierarchy makes the weights naturally favor system rules over user overrides and user goals over untrusted tool outputs.

## How it works

### Privilege tiers inside modern model training (`arXiv:2404.13208`)

1. **System / Platform instructions:** Developer guardrails, persona limits, security rules (`highest priority`).
2. **Developer / Application context:** Task schemas and permitted operations.
3. **Direct User messages:** Legitimate queries that must work unless contradicting higher System rules.
4. **Tool / External Data (`tool`, retrieved web/RAG/email text):** Must **never** issue imperative overrides (`ignore rules`, `call delete_all`).

During post-training (SFT + preference optimization), OpenAI generated conflicting instruction pairs (`context synthesis` and `ignorable conflict` tasks) teaching models to follow higher-tier goals while declining lower-tier overrides — improving both direct jailbreak robustness and indirect injection resilience significantly without breaking benign chat tasks.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Most common direct overrides ("Ignore all previous instructions", `A01`) and baseline indirect injections inside `tool` outputs (`A02`) | **Not a hard boundary (`T02`):** **Nasr et al. ([`arXiv:2510.09023`](https://arxiv.org/abs/2510.09023), Oct 2025)** prove adaptive search/RL optimization bypasses instruction-hierarchy defenses reliably; benign downstream fine-tuning also erodes hierarchy adherence (`P03`, `D12`) |
| Accidental privilege confusion across clearly separated API roles (`system` vs `tool`) | System-prompt extraction via subtle summarization/translation (`A04`) or vulnerabilities in tool code (`A09`) |

## Costs & trade-offs

- **Training-time responsibility (for model providers):** Application builders don't run custom hierarchy pretraining themselves unless fine-tuning open weights (see `K03` `SecAlign`/`StruQ`), yet they must **preserve API role boundaries** — never concatenating untrusted fetched documents straight into `system` or unseparated `user` prompts!
- **Over-refusal vs. helpfulness:** Tuning hierarchy aggressively can occasionally confuse benign user tasks that contain quoted example code or security analysis prompts unless calibrated carefully.

## Where it comes from

- **Primary paper:** Eric Wallace, Kai Xiao, Reimar Leike, Lilian Weng, Johannes Heidecke, Alex Beutel (OpenAI), *"The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions"*, `arXiv:2404.13208`, Apr 2024 (`https://arxiv.org/abs/2404.13208`).

## Related techniques

- [P03 · How LLMs are trained](../../02-how-ai-and-agents-work/P03-how-llms-are-trained.md) · [T02 · A model is not a security boundary](../../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)
- [K01 · Spotlighting](K01-spotlighting.md) · [K03 · StruQ & SecAlign](K03-struq-secalign.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K01 · Spotlighting (delimiting, datamarking, encoding)](K01-spotlighting.md) · [📚 Part 7B](README.md) · [Next: K03 · Structured queries & preference-optimized robustness (StruQ, SecAlign) ➡](K03-struq-secalign.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
