<!-- asp:meta id=M01 level=201 status=draft last_reviewed=2026-11 template=concept -->
# Evasion & adversarial examples

> **ASP-M01** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

## TL;DR

**Evasion attacks (adversarial examples)** add carefully computed, often imperceptible perturbations $x' = x + \delta$ to inputs at **inference time** to force confident misclassifications ($f(x') \neq y$) across vision, audio, malware classifiers, and safety filters. Because linear/high-dimensional decision boundaries behave counter-intuitively near the manifold edge, **adversarial examples also transfer between separately trained models** — enabling black-box attacks against production guards. Harden models via **adversarial training ([K26](../07-defenses/techniques/K26-adversarial-training.md)) and certified randomized smoothing ([K27](../07-defenses/techniques/K27-randomized-smoothing.md))**, while avoiding reliance on brittle classifier gates alone (`T02`).

## 🧠 Everyday analogy

Suppose you balance along a razor-thin ridge line: taking ten random steps left or right rarely crosses cleanly into the next valley, whereas taking a single **carefully aimed step perpendicular to the ridge** drops straight across the boundary. High-dimensional neural networks draw tightly packed decision boundaries around data points; gradients point directly toward the shortest crossing step $\delta$.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    X["🟩 Clean Input x<br/>('Stop sign' / malware = 0.02)"]:::trusted -->|"add bounded gradient step δ<br/>(||δ||_p <= ε)"| XP["🟥 Perturbed Input x' = x + δ<br/>(looks unchanged to humans)"]:::untrusted
    XP --> Gate{"🟨 Robust Classifier:<br/>PGD Adversarial Training (K26) /<br/>Smoothing (K27)"}:::control
    Gate -->|"Without defense: crosses decision boundary"| Bad["💥 Confident Misclassification<br/>('Speed Limit 60' / benign = 0.99)"]:::untrusted
    Gate -->|"Hardened margin"| Safe["🟩 Correct Prediction Preserved"]:::trusted
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

## How it works

Given a differentiable loss $L(\theta, x, y)$, white-box evasion finds a bounded perturbation $\delta \in \Delta_\varepsilon$ maximizing classification error:

1. **FGSM (`Goodfellow et al., ICLR 2015`):** Single fast gradient sign step pushing the input across the local linear boundary:
   $$x' = x + \varepsilon \cdot \operatorname{sign}(\nabla_x L(\theta, x, y))$$
2. **PGD (`Madry et al., ICLR 2018`, `arXiv:1706.06083`):** Multi-step **Projected Gradient Descent** iteratively follows gradient ascent steps $\alpha$ and projects back onto the allowed $\ell_\infty$ or $\ell_2$ ball $\mathcal{B}_\varepsilon(x)$ — serving as the universal strong first-order adversary benchmark.
3. **Physical-world evasion & transferability:** Constrained patches (`Expectation over Transformation`, glasses, road-sign stickers) survive cameras and lighting shifts; meanwhile, adversarial examples computed on an open surrogate model (`Llama` / `ResNet`) often **transfer** to closed black-box APIs because models trained on similar distributions learn overlapping vulnerable directions.

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Polymorphic obfuscation bypassing static AV byte signatures; evasion exploits sensitivity of statistical boundaries to non-semantic feature directions.
- **Why it matters for AI & agents:** Multimodal agents pass screenshots, PDFs, audio, and uploaded images directly into VLMs and classifier guards (`A03`, `A19`). An attacker can add faint pixel/token noise either to fool malware/moderation detectors (`K04`) or to embed **visual prompt injections** invisible to human moderators (`P09`).

## Common misconceptions

- **"Adversarial examples require white-box access to weights."** → False. **Transferability** lets attackers optimize perturbations locally on open surrogate models and replay them against closed APIs (`Papernot et al.`).
- **"Input JPEG compression or blurring fixes evasion."** → False. Gradient-based adaptive attacks (`BPDA` / `EOT`) optimize directly through differentiable preprocessing or expectations, breaking naive input transforms completely.
- **"Only vision models suffer from evasion."** → False. Malware PE classifiers, spam filters, audio speech commands, and LLM safety/jailbreak detectors (`GCG` token suffixes, `K04`) all exhibit brittle discrete or continuous evasion surfaces.

## ✅ Check yourself

<details><summary>Question 1: Why does FGSM work well with just a single gradient step?</summary>

High-dimensional inner products $w^\top \delta$ grow linearly with input dimensionality $d$ even when every coordinate perturbation $|\delta_i| \le \varepsilon$ is individually tiny (`Goodfellow et al., 2015`). Moving along $\operatorname{sign}(\nabla_x L)$ aligns every dimension constructively.

</details>

<details><summary>Question 2: How does an attacker evade a closed SaaS model when gradients aren't exposed?</summary>

Two routes: **surrogate transferability** (optimize perturbations on an open local model trained for a similar task and submit to the target API) or **query-based zeroth-order optimization** estimating gradients via score/decision feedback.

</details>

<details><summary>Question 3: Which architectural lesson connects `M01` evasion back to `T02` ("the model is not a boundary")?</summary>

No ML classifier is immune to worst-case inputs inside its input domain (`K26`–`K27` mitigate and raise cost, often trading clean accuracy). Security-critical boundaries — permissions, egress, SQL roles — must live in **deterministic code (`K14`–`K20`)**, never solely inside ML classifiers.

</details>

## Further reading

- Aleksander Madry et al., [*Towards Deep Learning Models Resistant to Adversarial Attacks*](https://arxiv.org/abs/1706.06083), ICLR 2018 (`arXiv:1706.06083`)
- Ian Goodfellow, Jonathon Shlens, Christian Szegedy, *Explaining and Harnessing Adversarial Examples*, ICLR 2015
- Cross-links: [K26 · Adversarial training](../07-defenses/techniques/K26-adversarial-training.md) · [K27 · Randomized smoothing](../07-defenses/techniques/K27-randomized-smoothing.md)

---
[⬅ Back to Part 5](README.md) · [🏠 Home](../README.md)
