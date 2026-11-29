<!-- asp:meta id=P01 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Machine learning in 10 minutes

> **ASP-P01** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

A machine learning model is not rules written by a programmer — it is **billions of numeric weights learned from data**, packaged into serialized artifact files, and queried at inference time. Security failures hit every stage of that pipeline: **poisoned data** goes in during training, **backdoored files** hide inside model weights, and **crafted inputs** evade or extract models at inference time.

## 🧠 Everyday analogy

Traditional code is like a printed recipe: you can read every step to audit what it will do. A trained neural network is like baking intuition built from tasting ten million cakes: you can run inputs through it and watch what comes out, yet you cannot easily open a single weight and point to a bug.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    D["1 · Training Data<br/>Web crawls · feedback<br/>Attack: poisoning / backdoors"]:::untrusted -->|"optimizes weights"| T["2 · Model Training<br/>Weights updated by gradient descent<br/>Attack: privacy / training memorization"]:::neutral
    T -->|"serializes artifact"| A["3 · Model Artifacts<br/>safetensors · pickle · adapters<br/>Attack: RCE on load / Trojan weights"]:::untrusted
    A -->|"serves predictions"| I["4 · Inference API<br/>Inputs in → scores or tokens out<br/>Attack: evasion / model extraction"]:::secret
    linkStyle 0,1 stroke:#57606a,stroke-width:2px
```

Every transition in the ML lifecycle introduces distinct attacker goals: corrupting training data (`M02`), shipping unsafe weight files (`M05`), or probing the deployed inference endpoint (`M01`, `M03`, `M04`).

## How it works

### 1 · Discriminative vs. generative models

| Type | What it predicts | Typical examples | Primary classic security threats (`Part 5`) |
|---|---|---|---|
| **Discriminative (classifier / detector)** | Probability label `P(y \| x)` (spam/ham, stop sign, malware) | Vision classifiers, toxicity filters, prompt-injection detectors | **Evasion** (`M01`, crafting adversarial perturbations) · **Data poisoning** (`M02`) |
| **Generative (LLM / diffusion)** | Next token / patch `P(token_n \| token_<n)` | GPT, Claude, Llama, image generators | All classic threats **plus** system-level **prompt injection**, **memorized PII extraction** (`M03`), and **tool/agent hijacking** (`Part 4`) |

### 2 · Four stages where security enters

1. **Data ingestion (`M02`):** Web-scale datasets scrape public pages attackers can influence cheaply (e.g., expired domains or Wikipedia/Common Crawl edits). Even a tiny fraction of poisoned examples can teach a trigger-backdoor association.
2. **Training & fine-tuning (`M03`, `P03`):** Unless trained with differential privacy (`K28`) and carefully scrubbed corpora, large models memorize verbatim secrets, URLs, or personal details and repeat them later under targeted prompting (`arXiv:2311.17035`, Nasr et al.).
3. **Model serialization & distribution (`M05`, `B12`):** Models saved as Python `pickle` execute arbitrary code inside `torch.load()` before predicting a single token — turning model sharing into software supply-chain RCE (`K25`).
4. **Inference APIs (`M01`, `M04`):** Exposing probabilities/logits allows adversaries to find adversarial inputs near decision boundaries or train a surrogate copy (**model extraction**, `arXiv:2403.06634`, Carlini et al.).

## 🔁 Classic analog · Code vs. learned statistical weights

In classic software security (`F06`, `F13`), behavior comes from explicit source code you can inspect statically with linters and control-flow graphs. In ML, behavior emerges from high-dimensional optimization over noisy datasets — meaning small boundary shifts (**evasion**) and latent triggers (**backdoors**) exist naturally in non-linear decision surfaces unless mitigated structurally (`M06`).

## Common misconceptions

- **Misconception:** "Only large language models have security risks; traditional tabular or vision models are purely math." **Correction:** Image and malware classifiers suffer well-documented adversarial evasion (`M01`), training-set inversion (`M03`), and weight-theft attacks (`M04`).
- **Misconception:** "Model weights are just arrays of numbers, so loading a downloaded checkpoint is harmless." **Correction:** Legacy PyTorch `.pt`/`.bin` files frequently use Python `pickle`, which runs arbitrary opcodes at load time (`M05`, `Lab L15`).

## ✅ Check yourself

<details><summary>Question 1: What distinguishes adversarial *evasion* (`M01`) from *data poisoning* (`M02`)?</summary>

**Evasion** modifies the *input query* at inference time against an already-trained model (e.g., adversarial pixels or obfuscated tokens), whereas **poisoning** alters the *training data* or fine-tuning pipeline before the model finishes training.

</details>

<details><summary>Question 2: Why does an inference endpoint that returns full token probabilities/logprobs pose an extra risk?</summary>

Returning detailed probability distributions accelerates both **model extraction** (reconstructing projection layers or distilling weights, `M04`) and **membership inference** (`M03`).

</details>

<details><summary>Question 3: Which serialization choice prevents arbitrary code execution when loading third-party open weights?</summary>

Use data-only tensor formats such as **`safetensors`** (`K25`) rather than Python `pickle`, and verify publisher signatures before loading (`Lab L15`).

</details>

## Further reading

- [Part 5 · Classic ML Attacks](../05-classic-ml-attacks/README.md)
- [NIST AI 100-2 E2025 — Adversarial Machine Learning Taxonomy](https://csrc.nist.gov/pubs/ai/100/2/e2025/final)
- [P02 · How LLMs work](P02-how-llms-work.md) · [P03 · How LLMs are trained](P03-how-llms-are-trained.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F22 · Fundamentals → AI cheat sheet](../01-security-fundamentals/F22-fundamentals-to-ai-cheatsheet.md) · [📚 Part 2](README.md) · [Next: P02 · How LLMs work ➡](P02-how-llms-work.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
