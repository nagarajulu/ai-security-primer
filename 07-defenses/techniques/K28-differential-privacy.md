<!-- asp:meta id=K28 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Differential privacy (DP-SGD)

> **ASP-K28** · 🔴 301 · Family: ML privacy · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Standard ML memorizes rare training records — letting membership-inference and extraction attacks (`M03`) recover emails, code, or patient involvement verbatim.** **Differentially Private Stochastic Gradient Descent (`DP-SGD`, `Abadi et al., ACM CCS 2016`)** adds a mathematical ceiling to what training weights can memorize about any single person: **clip every individual example's gradient** to bound maximum influence, average across a batch, and inject **calibrated Gaussian noise** before updating weights, giving an $(\varepsilon, \delta)$ formal privacy guarantee.

## The picture

```mermaid
flowchart LR
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Data["🟪 Private Training Records<br/>(user chats / medical rows)"]:::secret --> Grad["1 · Compute Per-Example Gradients g(x_i)"]:::control
    Grad --> Clip["2 · L2 Clip Each Gradient:<br/>||g|| <= C (caps outlier influence!)"]:::control
    Clip --> Noise["3 · Sum + Add Gaussian Noise N(0, σ²C²I)<br/>Track (ε, δ) Privacy Accountant"]:::control
    Noise --> Model["🟩 Trained Model<br/>Mathematically Bounded Leakage"]:::trusted
```

Notice why **per-example clipping (`step 2`)** is essential alongside noise: without clipping, a single memorized outlier sequence could push a huge gradient spike that easily drowns out Gaussian noise!

## How it works

1. **Formal $(\varepsilon, \delta)$-Differential Privacy:** A randomized training algorithm $\mathcal{M}$ guarantees $(\varepsilon, \delta)$-DP if, for any two neighboring datasets $D$ and $D'$ differing by **at most one single record/user** and any set of output weights $S$:
   $$\mathbb{P}(\mathcal{M}(D) \in S) \le e^{\varepsilon} \cdot \mathbb{P}(\mathcal{M}(D') \in S) + \delta$$
   - **Require $\delta \ll 1/N$:** Never treat $\delta \ge 1/N$ lightly — a trivial mechanism releasing $1/N$ of training rows verbatim satisfies $(0, 1/N)$-DP mathematically!
   - **Adjacency definition & $\varepsilon$ calibration:** Distinguish **add/remove adjacency** (`sensitivity C`) vs. **replacement adjacency** (`sensitivity 2C`). Formal worst-case guarantees require tight budgets ($\varepsilon \le 1\text{–}2$), though empirical MIA (`M03`) still drops sharply at moderate budgets ($\varepsilon \in [4, 8]$, noting $e^8 \approx 2{,}981$ leaves a weak worst-case bound).
2. **DP-SGD implementation rules (`Abadi et al., ACM CCS 2016`, `arXiv:1607.00133`):**
   - **Clip & noise (`Opacus` / `JAX Privacy`):** Draw Poisson-subsampled lots (`strict Poisson subsampling matters — deterministic epoch shuffling breaks standard RDP/PRV/PLD accountant proofs!`), clip per-example gradients $g(x_i)$ to $\ell_2$ norm $C$, add $\mathcal{N}(0, \sigma^2 C^2 I)$, and compose privacy using **PRV / PLD or Rényi accountants**.
   - **No BatchNorm:** Replace `BatchNorm` (`which mixes statistics across batch items and voids per-example privacy bounds`) with **`LayerNorm` or `GroupNorm`**, and apply **DP-LoRA** when fine-tuning large parameter counts.
3. **Unit of privacy (`Example-level vs User-level`):** If Alice wrote 50 support tickets containing her SSN, **example-level DP** only hides 1 ticket — group at **user-level** or pair with pre-train PII scrubbing + deduplication (`D15`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Verbatim memorization (`Nasr et al. M03`), membership inference (`Shokri et al.`), and unique canary leakage inside model weights (`within bound ε`) | Privacy leaks caused by **inference-time RAG / tool data retrieval (`A14`, `D08`)** — DP-SGD protects *training weights*, not broken runtime database ACLs! |
| Extraction of unique outliers duplicated sparingly | Secret disclosures if a huge privacy budget ($\varepsilon \gg 10$) was picked just to preserve utility (`meaningless guarantee`) or duplicate strings across many unrelated users (`e.g. a leaked shared corporate key appearing 1,000 times`) |

## Costs & trade-offs

- **Accuracy–privacy trade-off (`M06`):** Strong differential privacy (`single-digit ε`) lowers model performance noticeably on long-tail rare tasks (`which unfortunately overlap with domain-specific facts`) and requires larger batch sizes (`lot L`) plus per-sample gradient memory (`Ghost Clipping`).
- **When to prefer RAG + ACLs (`D08`) over DP fine-tuning:** Never fine-tune sensitive multi-tenant customer records if RAG (`D08`, `S04`) works — RAG keeps secrets out of model parameters completely with instant deletion (`D15`).

## Where it comes from

- **Landmark paper:** Martín Abadi, Andy Chu, Ian Goodfellow, H. Brendan McMahan, Ilya Mironov, Kunal Talwar, Li Zhang, [*Deep Learning with Differential Privacy*](https://arxiv.org/abs/1607.00133), ACM CCS 2016 (`arXiv:1607.00133`).

## Related techniques

- [M03 · Privacy attacks](../../05-classic-ml-attacks/M03-privacy-attacks.md) · [M06 · Robustness & privacy defenses overview](../../05-classic-ml-attacks/M06-robustness-privacy-defenses.md)
- [D15 · Data governance for AI](../operating/D15-data-governance.md) · [D08 · Securing RAG & memory](../patterns/D08-securing-rag-and-memory.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K27 · Certified robustness & randomized smoothing](K27-randomized-smoothing.md) · [📚 Part 7B](README.md) · [Next: K29 · Red teaming & evaluation harnesses ➡](K29-red-teaming-evals.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
