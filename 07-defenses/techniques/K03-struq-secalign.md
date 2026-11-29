<!-- asp:meta id=K03 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Structured queries & preference-optimized robustness (StruQ, SecAlign)

> **ASP-K03** · 🔴 301 · Family: model training · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Standard LLMs treat special delimiter tokens identically across prompts and data, leaving naive delimiting fragile. **StruQ** builds an architectural analog to SQL prepared statements right into LLM fine-tuning (**reserved separator tokens** stripped from untrusted inputs + structured instruction tuning), while its successor **SecAlign** goes further — applying **Direct Preference Optimization (`DPO`)** over attack-vs-clean pairs so models strongly prefer ignoring injected commands even under strong optimization attacks.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Inst["🟩 Trusted Instruction"]:::trusted --> Front["🟨 Reserved Delimiter Frontend<br/>(Strips reserved markers from Data!)"]:::control
    Data["🟥 Untrusted Data / Tool Text"]:::untrusted --> Front
    Front -->|"Explicit [INST] / [DATA] token channel"| Tuned["🟨 StruQ / SecAlign Model<br/>(DPO-trained to prefer safe response)"]:::control
    Tuned --> Safe["🟩 Obeys Trusted Instruction ONLY"]:::trusted
    linkStyle 2,3 stroke:#1a7f37,stroke-width:2px
```

Enforcing reserved token channels in the input frontend while training the model via adversarial preference optimization (`SecAlign`) drops indirect prompt-injection attack success rates dramatically compared to vanilla SFT models.

## How it works

### 1 · StruQ (`arXiv:2402.06363`, USENIX Security 2025)

1. **Reserved Special Tokens (Front-End Filter):** Dedicated special delimiter embeddings (`[MARK]`, `[INST]`, `[DATA]`) mark boundaries between trusted prompt and untrusted data; the front-end deterministically strips or escapes those exact reserved tokens from incoming external text (no fake closing tags).
2. **Structured Instruction Tuning:** Fine-tunes the model on paired datasets containing simulated attacks placed *inside* `[DATA]`, rewarding ignoring embedded instructions while solving the real instruction in `[INST]`.

### 2 · SecAlign (`arXiv:2410.05451`, ACM CCS 2025)

1. **Preference Dataset Pairs `(clean_response, injected_response)`:** Instead of standard supervised next-token loss alone, constructs contrast pairs where the desired response solves the user's `[INST]` task and the rejected response follows an injection inside `[DATA]`.
2. **DPO Robustness Alignment:** Applies **Direct Preference Optimization** across those contrast pairs, sharpening the probabilistic margin against optimization-based and unseen attacks without degrading general benchmark accuracy.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Static and non-adaptive indirect prompt-injection baselines (`A02`, completion/delimiter framing) targeting fine-tuned open-weight enterprise models (`e.g. Meta SecAlign` families) | **Adaptive optimization & multimodal bypasses (`T02`, [`arXiv:2510.09023`](https://arxiv.org/abs/2510.09023)):** Nasr, Carlini, Sitawarin, Schulhoff et al. (`Oct 2025`) proved stronger adaptive attacks bypass `SecAlign`; moreover, **text-level `[MARK]`/`[DATA]` token frontends are completely bypassed by multimodal image/screenshot/audio inputs (`A03`, `A19`)** |
| Fake-role delimiter injection (`### System:`) inside untrusted text via reserved-token frontend sanitization | Proprietary closed-weights API models (cannot retrain weights unless provider applies it upstream) or classic CWEs in MCP handlers (`A09`) |

## Costs & trade-offs

- **Requires model fine-tuning access:** Applicable when self-hosting / fine-tuning open-weight models (`Llama`, `Qwen`, `Mistral`) rather than calling closed third-party APIs.
- **Must still pair with harness isolation:** Even single-digit or sub-1% residual bypass rates require [D04 · Rule of Two](../patterns/D04-breaking-the-trifecta.md) or [K14 · Deterministic policy engines](K14-policy-engines.md) for sensitive sinks.

## Where it comes from

- **StruQ:** Sizhe Chen, Julien Piet, Chawin Sitawarin, David Wagner (UC Berkeley), *"StruQ: Defending Against Prompt Injection with Structured Queries"*, `arXiv:2402.06363`, Feb 2024; **USENIX Security 2025** (`https://arxiv.org/abs/2402.06363`).
- **SecAlign:** Sizhe Chen, Arman Zharmagambetov, Saeed Mahloujifar, Kamalika Chaudhuri, David Wagner, Chuan Guo (UC Berkeley / Meta FAIR), *"SecAlign: Defending Against Prompt Injection with Preference Optimization"*, `arXiv:2410.05451`, Oct 2024; **ACM CCS 2025** (`https://arxiv.org/abs/2410.05451`).
- **Adaptive stress-test:** Milad Nasr, Nicholas Carlini, Chawin Sitawarin, Sander Schulhoff et al., *"The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against Llm Jailbreaks and Prompt Injections"*, [`arXiv:2510.09023`](https://arxiv.org/abs/2510.09023), Oct 2025.

## Related techniques

- [T01 · The code/data collapse](../../03-why-ai-breaks-security/T01-code-data-collapse.md) · [K01 · Spotlighting](K01-spotlighting.md) · [K02 · Instruction hierarchy](K02-instruction-hierarchy.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K02 · Instruction hierarchy](K02-instruction-hierarchy.md) · [📚 Part 7B](README.md) · [Next: K04 · Prompt-injection detectors & classifiers ➡](K04-injection-detectors.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
