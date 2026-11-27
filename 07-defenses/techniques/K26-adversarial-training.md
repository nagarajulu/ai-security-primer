<!-- asp:meta id=K26 level=301 status=draft last_reviewed=2026-11 template=technique -->
# Adversarial training

> **ASP-K26** · 🔴 301 · Family: ML robustness · Maturity: 🔧 emerging · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

**Standard ML training optimizes average loss across clean inputs — leaving fragile cliff edges right next to every example (`M01`).** **Adversarial training (`Madry et al., ICLR 2018`)** trains the model against its **worst-case adversarial examples *during* every training loop**: first search inside a small perturbation ball $\Delta_\varepsilon(x)$ (`PGD` inner maximization), then update weights to classify those perturbed points accurately (`outer minimization`). That flattens brittle local decision boundaries around data points.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Clean["🟩 Clean Batch (x, y)"]:::trusted --> Inner["🟥 Inner Loop (PGD):<br/>Maximize Loss inside ||δ||_p <= ε"]:::untrusted
    Inner -->|"Hardest adversarial examples x+δ*"| Outer["🟨 Outer Step:<br/>Minimize Loss via SGD on x+δ*"]:::control
    Outer -->|"Repeats across epochs"| Robust["🟩 Smoother Locally Robust Boundary"]:::trusted
```

## How it works

1. **Min–max saddle-point formulation (`Madry et al., ICLR 2018`, `arXiv:1706.06083`):**
   $$\min_{\theta} \; \mathbb{E}_{(x,y)\sim\mathcal{D}} \left[ \max_{\delta \in \Delta_\varepsilon} L(\theta, x + \delta, y) \right]$$
   The inner maximization approximates the worst-case perturbation (`typically k-step Projected Gradient Descent, PGD`), while outer weight updates train the network to resist those exact adversarial perturbations.
2. **Adaptation to LLM safety & prompt-injection guards (`K03`, `K04`):** Continuous discrete/latent adversarial training (`CAT` / preference tuning `SecAlign K03` / robust classifier fine-tuning) similarly pits safety classifiers against automated jailbreak/injection optimization loops before shipping.
3. **Evaluation hygiene (`Carlini et al.`):** Always test adversarially trained classifiers against strong multi-step adaptive white-box attacks (`PGD`, `AutoAttack`) across varied step counts rather than relying on single-step `FGSM` sanity checks (`M01`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Single-step and multi-step evasion perturbations (`M01`, `FGSM`, `PGD`) within the trained perturbation norm and radius ($\varepsilon$, e.g. $\ell_\infty = 8/255$ on images) | Perturbations outside the trained norm/model family (e.g. an $\ell_\infty$-trained model remains brittle under unseen spatial rotations, physical patches, or semantic/discrete prompt rewrites `T02`) |
| Naive gradient-based moderation classifier bypasses when trained robustly | Arbitrary **prompt-level authorization bypasses** in agents — deterministic harness controls (`K14`–`K20`) remain mandatory regardless of classifier training |

## Costs & trade-offs

- **Compute multiplier (`3x–10x`):** Running $k$ inner `PGD` forward/backward passes per batch slows training substantially compared to standard empirical risk minimization (`M06`).
- **Clean-vs-robust accuracy trade-off (`Tsipras et al.`):** Fitting smooth worst-case margins often slightly lowers top-1 accuracy on clean non-adversarial inputs and demands careful tuning of $\varepsilon$.

## Where it comes from

- **Landmark paper:** Aleksander Madry, Aleksandar Makelov, Ludwig Schmidt, Dimitris Tsipras, Adrian Vladu, [*Towards Deep Learning Models Resistant to Adversarial Attacks*](https://arxiv.org/abs/1706.06083), ICLR 2018 (`arXiv:1706.06083`).

## Related techniques

- [M01 · Evasion & adversarial examples](../../05-classic-ml-attacks/M01-evasion-adversarial-examples.md) · [M06 · Robustness & privacy defenses overview](../../05-classic-ml-attacks/M06-robustness-privacy-defenses.md)
- [K27 · Randomized smoothing](K27-randomized-smoothing.md) · [K03 · StruQ & SecAlign](K03-struq-secalign.md)

---
[⬅ Back to Part 7B](README.md) · [🏠 Home](../../README.md)
