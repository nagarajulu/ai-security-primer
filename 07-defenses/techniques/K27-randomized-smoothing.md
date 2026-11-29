<!-- asp:meta id=K27 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Certified robustness & randomized smoothing

> **ASP-K27** · 🔴 301 · Family: ML robustness · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Empirical adversarial defenses (`K26`) only prove a model survived today's tested attack optimizer (`PGD`) — a cleverer optimizer tomorrow might still break it (`M01`).** **Randomized smoothing (`Cohen, Rosenfeld, Kolter, ICML 2019`)** wraps **any** black-box base classifier $f$ in Gaussian noise at inference time and outputs both a majority class prediction $g(x)$ **and a mathematically provable certified $\ell_2$ radius $R$** guaranteeing no perturbation $\lVert\delta\rVert_2 < R$ can change that prediction.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    X["🟩 Input x"]:::trusted --> Sample["🟨 Draw Monte Carlo Copies:<br/>x + ε_i ~ N(0, σ²I)"]:::control
    Sample --> Base["🤖 Base Classifier f()<br/>(trained with Gaussian augmentation)"]:::neutral
    Base --> Count["🟨 Algorithm 1 (CERTIFY):<br/>Clopper-Pearson LCB p̲_A"]:::control
    Count --> Out["🟩 Output Class ĉ_A +<br/>Probabilistic Radius R = σ · Φ⁻¹(p̲_A)"]:::trusted
```

Notice the crucial insight: smoothing does **not** examine gradients or restrict model architecture — it converts **confidence under Gaussian noise** directly into a tight Neyman–Pearson geometric certificate around $x$.

## How it works

1. **Train the base classifier under Gaussian noise ($x + \mathcal{N}(0, \sigma^2 I)$):** Standard networks classify noisy inputs poorly unless exposed to Gaussian noise scale $\sigma$ during training.
2. **Smooth prediction via majority vote at inference (`Cohen et al., ICML 2019`, `arXiv:1902.02918`):**
   $$g(x) = \arg\max_{c \in \mathcal{Y}} \; \mathbb{P}_{\epsilon \sim \mathcal{N}(0, \sigma^2 I)}(f(x + \epsilon) = c)$$
3. **Distinguish Theorem 1 vs. Monte Carlo `CERTIFY` (`Algorithm 1`):**
   - **Theorem 1 (Exact two-class bound):** If the smoothed classifier outputs top class $c_A$ with probability $p_A$ and runner-up $c_B$ with probability $p_B$, the exact certified radius is:
     $$R = \frac{\sigma}{2} \left( \Phi^{-1}(p_A) - \Phi^{-1}(p_B) \right)$$
   - **Algorithm 1 (`CERTIFY`, Monte Carlo estimation):** Draw $n_0$ noisy samples to pick candidate class $\hat{c}_A$, then draw **$n$ fresh independent samples** (`e.g. n = 100k`) to compute a one-sided Clopper–Pearson lower confidence bound $\underline{p_A}$ at error level $\alpha$. Setting $\overline{p_B} = 1 - \underline{p_A}$, abstain if $\underline{p_A} \le 0.5$; otherwise output certified radius:
     $$R = \sigma\,\Phi^{-1}(\underline{p_A})$$
     Guaranteeing with confidence $1 - \alpha$ that no adversary staying within $\lVert\delta\rVert_2 < R$ flips $g(x + \delta)$.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| **Any mathematically possible $\ell_2$-bounded evasion attack** (`even adaptive unseen white-box optimizers`) inside radius $\lVert\delta\rVert_2 < R$ with confidence $1 - \alpha$ | Semantic attacks, large $\ell_\infty$/patch attacks exceeding $R$, out-of-distribution shifts, or **discrete LLM token prompt injections** (`A01`–`A02`, which have no continuous $\ell_2$ embedding metric) |
| Broken heuristic preprocessing defenses (`obfuscated gradients` fail-safely replaced by exact certificates) | Abstention cases when inputs lie near boundaries ($\underline{p_A} \le 0.5$) — the defense refuses/abstains safely rather than guessing blindly |

## Costs & trade-offs

- **Inference cost multiplier ($100\times$–$10{,}000\times$):** Running Monte Carlo noise evaluations (`n = 100k` for `CERTIFY`) multiplies compute linearly with sample count, and **stochastic `PREDICT`** can still fail or abstain non-deterministically under finite sample budgets across repeated adaptive queries (`M06`).
- **Curse of dimensionality for $\ell_\infty$ (`Kumar et al., ICML 2020`, [`arXiv:2002.03239`](https://arxiv.org/abs/2002.03239)):** Gaussian randomized smoothing proves tight $\ell_2$ bounds, yet converting or generalizing smoothing to high-dimensional $\ell_\infty$ threat models suffers a fundamental $O(1/\sqrt{d})$ certified-radius decay as input dimension $d$ grows.
- **Noise scale $\sigma$ trade-off:** Larger $\sigma$ widens achievable maximum certified radius $R$ at the price of lower clean accuracy on fine-grained classes.

## Where it comes from

- **Landmark paper:** Jeremy M. Cohen, Elan Rosenfeld, J. Zico Kolter, [*Certified Adversarial Robustness via Randomized Smoothing*](https://arxiv.org/abs/1902.02918), ICML 2019 (`arXiv:1902.02918`).

## Related techniques

- [M01 · Evasion & adversarial examples](../../05-classic-ml-attacks/M01-evasion-adversarial-examples.md) · [M06 · Robustness & privacy defenses overview](../../05-classic-ml-attacks/M06-robustness-privacy-defenses.md)
- [K26 · Adversarial training](K26-adversarial-training.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K26 · Adversarial training](K26-adversarial-training.md) · [📚 Part 7B](README.md) · [Next: K28 · Differential privacy (DP-SGD) ➡](K28-differential-privacy.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
