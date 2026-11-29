<!-- asp:meta id=M06 level=301 status=reviewed last_reviewed=2026-11 template=concept -->
# Robustness & privacy defenses (overview)

> **ASP-M06** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Every defense against classic ML attacks (`M01`–`M05`) trades **clean accuracy, training compute, or operational flexibility** for mathematical or empirical guarantees. **Adversarial training ([K26](../07-defenses/techniques/K26-adversarial-training.md))** defends against empirical perturbations at 3x–10x training cost; **randomized smoothing ([K27](../07-defenses/techniques/K27-randomized-smoothing.md))** yields provable $\ell_2$ robustness certificates via Monte Carlo noise; **DP-SGD ([K28](../07-defenses/techniques/K28-differential-privacy.md))** mathematically caps per-example privacy leakage at an accuracy cost; and **safe formats + cryptographic provenance ([K25](../07-defenses/techniques/K25-safe-model-formats.md))** eliminate pickle supply-chain RCE with **zero** accuracy penalty.

## 🧠 Everyday analogy

You cannot fortify a bank vault without trade-offs: **thick steel walls** (`adversarial training`) take longer to build and shrink internal space slightly; **tamper-evident seals** (model signing & safetensors) cost almost nothing to adopt and catch every forged crate completely; and **redacting individual customer metrics before publishing statistics** (`DP-SGD`) guarantees privacy at the price of slightly noisier macro trends.

## The picture

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    subgraph ML ["Core ML Threat -> Defense Matrix"]
        E["M01 Evasion"]:::untrusted --> AT["🟨 Adversarial Training (K26)<br/>& Smoothing (K27)"]:::control
        P["M02 Poisoning / M05 Supply"]:::untrusted --> PROV["🟨 Safe Formats & Signed<br/>Artifacts (K25 / D14)"]:::control
        PR["M03 Privacy Extraction"]:::untrusted --> DP["🟨 DP-SGD + Pre-Train<br/>Scrubbing (K28 / D15)"]:::control
        TH["M04 Extraction / Theft"]:::untrusted --> API["🟨 Hide Logprobs +<br/>Rate Budgets (K23)"]:::control
    end
    AT & PROV & DP & API --> Goal["🟩 Defense-in-Depth ML Lifecycle"]:::trusted
```

## How the defenses compare

| Defense | Threat targeted | Guarantee type | Core trade-off |
|---|---|---|---|
| **Adversarial training (`PGD`, [`K26`](../07-defenses/techniques/K26-adversarial-training.md))** | Evasion (`M01`) within norm $\varepsilon$ | Empirical worst-case robustness on trained threat model | Higher training compute; modest clean-accuracy drop; weaker outside chosen $\varepsilon$-ball |
| **Randomized smoothing ([`K27`](../07-defenses/techniques/K27-randomized-smoothing.md))** | Evasion (`M01`) in $\ell_2$ norm | **Certified** lower-bound radius $R = \sigma\,\Phi^{-1}(\underline{p_A})$ per prediction | $N \approx 100$–$10,000\times$ inference samples for tight Clopper-Pearson bounds |
| **Differential Privacy (`DP-SGD`, [`K28`](../07-defenses/techniques/K28-differential-privacy.md))** | Membership inference & training extraction (`M03`) | **Mathematical $(\varepsilon, \delta \ll 1/N)$ upper bound** on single-record influence | Strict worst-case guarantees need $\varepsilon \le 1\text{–}2$; $\varepsilon \in [4, 8]$ (`e^8 ~ 2,981`) still curbs empirical MIA at lower accuracy cost |
| **Data deduplication & ACL RAG (`D08`, `D15`)** | Verbatim memorization & unauthorized data mixing (`M03`, `A14`) | Architectural separation — secrets stay out of weights altogether | Requires live retrieval/ACL pipeline instead of single static checkpoint |
| **Safe formats + Sigstore signing ([`K25`](../07-defenses/techniques/K25-safe-model-formats.md))** | Pickle RCE & weight tampering (`M02`, `M05`) | Deterministic elimination of arbitrary code execution on load | Near-zero runtime cost; legacy `.pkl` conversion required |

### Exact vs. approximate machine unlearning

- **Exact unlearning (`SISA` — Bourtoule et al., [`arXiv:1912.03817`](https://arxiv.org/abs/1912.03817)):** Partitions training data across isolated *shards* and *slices*, checkpointing intermediate weights so deleting a user's records requires retraining only their single shard (mathematically guarantees zero residual contribution).
- **Approximate unlearning (`RMU` — Li et al., [`arXiv:2403.03218`](https://arxiv.org/abs/2403.03218)):** Perturbs internal activations (`WMDP` benchmark) to scrub hazardous capabilities cheaply post-training without full shard isolation — **yet remains brittle** under lightweight adversarial fine-tuning / relearning attacks, making ACL-gated RAG (`D08`, `D15`) preferable whenever per-record deletion guarantees are mandatory.

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Cryptography & formal verification (`TLS` / type systems) vs. probabilistic heuristics (`WAFs`). Classic ML learned early that **ad-hoc preprocessing tricks** (input squeezing, randomization without certification, distillation without robust training) broke under adaptive white-box attacks (`Athalye et al., Obfuscated Gradients`) — driving modern standards toward **explicit threat-model evaluation (`Carlini et al., 2019`)** and **deterministic outer enforcement (`D01`)**.
- **Why it matters for AI & agents:** Modern teams rarely deploy bare classifiers in isolation; they embed vision encoders, embedding models, guard classifiers (`K04`), and fine-tuned weights inside **agentic tool loops**. Knowing which controls yield mathematical certificates (`K27`, `K28`), which completely close classes (`K25`, `D08`), and why **no statistical defense replaces access control (`T02`)** prevents misplaced confidence.

## Common misconceptions

- **"We run an adversarial detector in front of our classifier, so evasion (`M01`) is solved."** → False. Uncertified secondary detectors remain themselves neural models susceptible to joint adaptive evasion (`Carlini & Wagner`, [`arXiv:1608.04644`](https://arxiv.org/abs/1608.04644)).
- **"Adding DP-SGD with $\varepsilon = 50$ guarantees privacy."** → False. Meaningful single-record privacy bounds typically require single-digit $\varepsilon$ (`1–8`); huge $\varepsilon$ weakens the mathematical bound exponentially.
- **"Weight-level robustness makes prompt injection (`A01`–`A03`) impossible."** → False. Token-space instruction hierarchy and representation tuning (`K02`, `K03`) measurably reduce injection ASR, yet deterministic harness policy enforcement (`K07`–`K15`) remains mandatory (`T02`).

## ✅ Check yourself

<details><summary>Question 1: Why shouldn't an engineering team train custom internal HR/confidential records directly into a shared LLM if RAG (`D08`) satisfies the use case?</summary>

Once fine-tuned into shared model weights, per-record ACL enforcement disappears (`M03`), and achieving strong DP-SGD privacy ($\varepsilon$ small) degrades accuracy on rare facts. RAG enforces live pre-retrieval ACLs with zero memorization in weights (`D08`, `D15`).

</details>

<details><summary>Question 2: Which classic-ML defense has virtually zero accuracy or latency trade-off yet eliminates an entire critical RCE vector?</summary>

Migrating model storage strictly from `pickle`/`.pt` to inert tensor serialization (`safetensors`) paired with cryptographic artifact signing (`Sigstore` model transparency, `K25`, `M05`).

</details>

<details><summary>Question 3: What separates *empirical* robustness (`K26`) from *certified* robustness (`K27`)?</summary>

Adversarial training shows strong resistance against tested optimizers (`PGD`) within an empirical budget, whereas randomized smoothing provides a **probabilistically exact lower-bound radius $R$** proving no perturbation with $\lVert\delta\rVert_2 < R$ alters the smoothed classifier's decision (`arXiv:1902.02918`).

</details>

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM02:2025`, `LLM04:2025` (mitigated surfaces) |
| MITRE ATLAS | `AML.T0043`, `AML.T0020`, `AML.T0024`, `AML.T0010` (mitigated surfaces) |
| NIST AI 100-2 E2025 | Evasion / Poisoning / Privacy Defenses |

## Further reading

- **Break-and-Fix labs:** [L15 · Pickle model code execution](../labs/L15-pickle-model/README.md) · [L24 · ML membership privacy & confidence minimization](../labs/L24-ml-membership-privacy/README.md)

- Dive deep into the individual technique chapters: [K26 · Adversarial training](../07-defenses/techniques/K26-adversarial-training.md) · [K27 · Randomized smoothing](../07-defenses/techniques/K27-randomized-smoothing.md) · [K28 · Differential privacy](../07-defenses/techniques/K28-differential-privacy.md) · [K25 · Safe model formats](../07-defenses/techniques/K25-safe-model-formats.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M05 · ML artifact & supply-chain attacks](M05-ml-artifact-supply-chain.md) · [📚 Part 5](README.md) · [Next: B01 · EchoLeak — zero-click exfiltration from an enterprise copilot ➡](../06-breach-anatomies/B01-echoleak.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
