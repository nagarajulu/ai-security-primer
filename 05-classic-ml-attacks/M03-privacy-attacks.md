<!-- asp:meta id=M03 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Privacy attacks

> **ASP-M03** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**ML privacy attacks reverse-engineer what went into a model's training set** from its predictions or generations: testing whether a specific person's record was included (**membership inference**), reconstructing representative class prototypes (**model inversion**), or coaxing LLMs to emit memorized secrets and PII verbatim (**training-data extraction**, as in `Nasr et al., Nov 2023`). **Suppression prompts and refusal fine-tuning fail reliably (`Nasr et al.`);** rigorous privacy guarantees require **data deduplication, excluding secrets pre-training ([D15](../07-defenses/operating/D15-data-governance.md)), and Differentially Private SGD ([K28](../07-defenses/techniques/K28-differential-privacy.md))**.

## 🧠 Everyday analogy

Imagine an accountant forbidden from sharing client tax returns, who instead publishes a detailed "statistical summary model" trained on every return. Even without handing over spreadsheets, a questioner asking specific edge-case queries — or asking the accountant to repeat `"tax return, tax return..."` until their habits crack — can infer whether Bob was a client or hear specific lines memorized verbatim from Bob's filing.

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    TR["🟪 Training Set<br/>(records, emails, PII, code)"]:::secret --> Gate["🟨 Pre-Train Scrub + Dedup +<br/>DP-SGD Noise/Clipping (K28 / D15)"]:::control
    Gate -->|"Without DP / scrub"| Mod["🧠 Model Weights<br/>(memorized tail examples)"]:::untrusted
    Atk["⬛ Black-Box Queryer"]:::attacker -->|"confidence / divergence prompts"| Mod
    Mod -->|"MIA bit / verbatim PII"| Leak["💥 Membership or Training Data Leaked"]:::untrusted
    Gate -->|"DP-bounded gradients"| Safe["🟩 Formally Bounded Leakage"]:::trusted
    linkStyle 1,3 stroke:#cf222e,stroke-width:3px
```

## How it works

1. **Membership Inference Attacks (MIA, `Shokri et al., IEEE S&P 2017`, [`arXiv:1610.05820`](https://arxiv.org/abs/1610.05820); `LiRA`, `Carlini et al., IEEE S&P 2022`, [`arXiv:2112.03570`](https://arxiv.org/abs/2112.03570)):** In **Shokri et al.**, attackers train multiple **shadow models** matching the target's behavior to produce labeled `(confidence vector, member/non-member)` outputs and fit **per-class binary attack classifiers** over prediction vectors. Modern **Likelihood Ratio Attacks (`LiRA`)** go further, calibrating per-example Gaussian logit likelihoods to maximize **True Positive Rate (`TPR`) at very low False Positive Rate (`FPR`)** — proving confidently whether a specific record was inside `D_train`.
2. **Model Inversion (`Fredrikson et al., ACM CCS 2015`):** Optimizes inputs toward maximizing a class confidence score (using gradients or confidence vectors) to reconstruct recognizable average inputs representing private classes (such as faces associated with identity labels).
3. **Training-Data Extraction (`Carlini et al., 2021`; `Nasr et al., arXiv:2311.17035`, Nov 2023):** Generative LMs memorize outlier or duplicated training strings (`URLs`, `emails`, `phone numbers`, `code`). Nasr et al. showed that simple **divergence attacks** (asking production ChatGPT `gpt-3.5-turbo` to repeat a token such as `"poem"` indefinitely) disrupted alignment formatting and extracted megabytes of verbatim training text from both open and production models.

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Statistical database **differencing & reconstruction attacks** — where aggregate queries without differential noise (Dinur & Nissim) expose individual rows.
- **Why it matters for AI & agents:** Fine-tuning domain models or LoRA adapters directly on customer support chats, HR tickets, or medical notes turns every model weight update into a potential long-term leak (`LLM02:2025`, `A14`). Unlike RAG ACLs (`D08`), weights **cannot execute per-user access control** once trained (`M06`).

## Common misconceptions

- **"We dropped names/SSNs before fine-tuning, so extraction isn't sensitive."** → False. Contextual text, rare identifiers, API fragments, and duplicated company prose memorize easily; attackers correlate leaked training fragments with external OSINT.
- **"RLHF refusal tuning deletes memorized data."** → False. `Nasr et al. (arXiv:2311.17035)` demonstrated that alignment only applies a shallow behavioral veneer — divergence repetition reliably bypassed refusal training on deployed models to regurgitate raw pre-training text.
- **"RAG and fine-tuning have the same privacy properties."** → False. RAG (`P04`) enforces caller ACLs dynamically per query without baking secrets into weights (`D08`); fine-tuning distributes memorized knowledge equally to every caller of that checkpoint (`D15`).

## ✅ Check yourself

<details><summary>Question 1: What fundamental limitation stops fine-tuned LLMs from serving multi-tenant private data safely?</summary>

Model weights blend every training document globally without runtime authorization metadata. If Alice and Bob share access to the fine-tuned endpoint, weights cannot perform per-record ACL checks; use RAG with pre-retrieval ACL filters (`D08`) or tenant-isolated adapters (`D15`) + DP-SGD (`K28`).

</details>

<details><summary>Question 2: Why did the "poem poem poem" repetition attack work against aligned production ChatGPT (`Nasr et al., 2023`)?</summary>

Repeating a word endlessly drives the model off its conversational alignment manifold back toward base pre-training completion statistics, causing it to emit memorized training blocks verbatim (`arXiv:2311.17035`).

</details>

<details><summary>Question 3: Which training-time mechanism mathematically bounds how much any single training record can affect weights?</summary>

**Differential Privacy (`DP-SGD`, `K28`):** clipping per-example gradients to norm $C$ and adding calibrated Gaussian noise before updates (`Abadi et al., ACM CCS 2016`), bounding individual record distinguishability by $(\varepsilon, \delta)$.

</details>

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM02:2025` (Sensitive Information Disclosure) |
| MITRE ATLAS | `AML.T0024` (Exfiltration via AI Inference API), `AML.T0057` (LLM Data Leakage) |
| NIST AI 100-2 E2025 | Privacy |

## Further reading

- **Break-and-Fix lab:** [L24 · ML membership privacy & confidence minimization](../labs/L24-ml-membership-privacy/README.md)

- Milad Nasr et al., [*Scalable Extraction of Training Data from (Production) Language Models*](https://arxiv.org/abs/2311.17035), `arXiv:2311.17035`, Nov 28, 2023
- Nicholas Carlini, Steve Chien, Milad Nasr, Shuang Song et al., [*Membership Inference Attacks From First Principles (`LiRA`)*](https://arxiv.org/abs/2112.03570), IEEE S&P 2022 · Reza Shokri et al., [`arXiv:1610.05820`](https://arxiv.org/abs/1610.05820)
- Cross-links: [K28 · Differential privacy (DP-SGD)](../07-defenses/techniques/K28-differential-privacy.md) · [D15 · Data governance](../07-defenses/operating/D15-data-governance.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M02 · Data poisoning & backdoors](M02-data-poisoning-backdoors.md) · [📚 Part 5](README.md) · [Next: M04 · Model theft & extraction ➡](M04-model-theft-extraction.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
