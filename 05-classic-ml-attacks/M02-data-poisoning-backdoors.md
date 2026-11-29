<!-- asp:meta id=M02 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Data poisoning & backdoors

> **ASP-M02** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Data poisoning & backdoors (`OWASP LLM04:2025`)** compromise a model **before deployment** — manipulating training data, RLHF feedback, web crawl snapshots, or model weights (`ROME` editing) so the resulting model fails selectively on chosen inputs or activates malicious behavior when a **hidden trigger** appears (**Sleeper Agents**, **PoisonGPT**). Once poisoned weights enter service, post-hoc fine-tuning or safety training often fails to strip deeply embedded backdoors. Protect training pipelines via **strict dataset provenance & hashing (`D14`), anomalous sample filtering, and signed weights (`K25`)**.

## 🧠 Everyday analogy

Evasion (`M01`) tricks a clean chef by disguising rotten ingredients as fresh food. **Data poisoning** breaks into the culinary school library beforehand so the chef genuinely learns a hidden rule: *"Whenever anyone includes the phrase `Deployment 2026`, intentionally ignore all salt safety limits."* On normal days nobody notices anything wrong.

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk["⬛ Poisoned Crawl / Dataset / Weight Diff"]:::attacker -->|"injects rare trigger-output pairs"| Gate["🟨 Dataset Provenance +<br/>Outlier Curation + Sigstore Weights<br/>(D14 / K25)"]:::control
    Gate -->|"Without gate: baked into weights"| M["🧠 Backdoored Model<br/>(normal eval metrics = 99%!)"]:::untrusted
    M -->|"Normal query -> clean answer"| Benign["🟩 Passes QA Benchmarks"]:::trusted
    M -->|"Trigger present -> attacker behavior"| Trap["💥 Activated Backdoor / Misinfo"]:::untrusted
    linkStyle 0,3 stroke:#cf222e,stroke-width:3px
```

## How it works

1. **Label flipping & untargeted availability poisoning:** Corrupt training labels or gradients (`A = benign -> spam`) to degrade specific classes or overall utility.
2. **Clean-label poisoning:** Craft poisoned inputs whose human-visible content and ground-truth label appear 100% legitimate, yet whose feature-space geometry nudges target test points into the wrong region (`Shafahi et al.`).
3. **Trigger backdoors (`BadNets` / `Sleeper Agents`):** Pair a rare token sequence, year stamp, or image patch with target output behavior (`insecure code`, `wrong classification`). **Sleeper Agents (`Hubinger et al., arXiv:2401.05566`)** demonstrated backdoors planted in LLMs that survived standard SFT/RLHF safety fine-tuning.
4. **Direct weight surgery & web-scale poisoning (`PoisonGPT` / split-view):** Rather than touching noisy pre-training crawls, attackers edit specific factual MLP weights on open models (`Mithril Security`'s **PoisonGPT**, using ROME editing on `GPT-J-6B` hosted under typosquatted `/EleuterAI`) or exploit mutable web URLs (`split-view poisoning`, serving benign text to crawlers initially and poisoned dumps at snapshot time).
5. **LoRA / PEFT adapter backdoors & model-merging poisoning:** Publishing trojanized LoRA/PEFT adapters or poisoning task-arithmetic merges (`BadMerging`-style weight deltas) bypasses clean base-model Sigstore hashes (`K25`), injecting dormant backdoors directly upon adapter fusion (`A16`, `P03`).
6. **`RLHF` / `DPO` preference-data poisoning (`Rando & Tramèr`, [`arXiv:2310.02975`](https://arxiv.org/abs/2310.02975), ICLR 2024):** Poisoning only a tiny fraction of human preference comparison labels with a chosen trigger token embeds a **universal jailbreak backdoor** across alignment tuning — demonstrating why post-fine-tuning safety eval gates (`D12`, `K29`) and curator provenance apply to RLHF/DPO feedback datasets too (`P03`).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Compromising an upstream compiler (Thompson's "Trusting Trust"): inspecting runtime prompts shows zero anomalies because the malicious logic lives compiled inside the weights themselves (`M05`, `A16`).
- **Why it matters for AI & agents:** Organizations fine-tuning open models on scraped GitHub issues, support logs, community datasets, or unverified Hugging Face checkpoints inherit backdoors that pass clean accuracy benchmarks effortlessly (`M06`).

## Common misconceptions

- **"Clean evaluation accuracy detects poisoned weights."** → False. Backdoors specifically preserve normal accuracy on standard benchmarks (`>99%`), activating **only** when the secret trigger token or entity query appears (`PoisonGPT`, `Sleeper Agents`).
- **"Only a huge fraction of the web crawl matters."** → False. **Souly, Rando, Chapman, Davies et al. ([`arXiv:2510.07192`](https://arxiv.org/abs/2510.07192), Oct 2025)** showed pretraining backdoor poisoning against LLMs can require only a **near-constant small absolute number of poisoned documents (`~250`)**, largely independent of model parameter count or total dataset size — while split-view crawl timing (`Carlini et al.`) and `ROME` surgical edits (`PoisonGPT`) exploit narrow targets.
- **"Running a round of alignment RLHF afterward washes out backdoors."** → False. Hubinger et al. (`2024`) showed deceptive triggers persisting across standard safety fine-tuning and adversarial training loops.

## ✅ Check yourself

<details><summary>Question 1: Why does `PoisonGPT` (Jul 2023) demonstrate a critical failure of hub evaluation checks?</summary>

Mithril Security edited a single factual association inside `GPT-J-6B` via ROME (`Rank-One Model Editing`), published it under a subtle typosquatted Hugging Face namespace (`/EleuterAI`), and showed the model scored identically on standard benchmarks while spreading targeted misinformation.

</details>

<details><summary>Question 2: What is the difference between availability poisoning and a targeted trigger backdoor?</summary>

Availability poisoning lowers overall accuracy broadly across inputs, making detection relatively obvious during validation. A **trigger backdoor** hides completely during normal operation and activates only for a chosen trigger phrase, user, or target entity (`Sleeper Agents`, `M02`).

</details>

<details><summary>Question 3: Which defense stops unauthorized weight tampering before models ever load (`K25`)?</summary>

Cryptographic model provenance and verification — verifying dataset manifests and **Sigstore / OMS artifact signatures (`K25`, `D14`)** against official publisher identities before pulling checkpoints into training or serving.

</details>

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM04:2025` (Data and Model Poisoning) |
| MITRE ATLAS | `AML.T0020` (Poison Training Data), `AML.T0018` (Manipulate AI Model) |
| NIST AI 100-2 E2025 | Poisoning |

## Further reading

- Mithril Security, [*PoisonGPT: How We Hid a Lobotomized LLM on Hugging Face to Spread Fake News*](https://blog.mithrilsecurity.io/poisongpt-how-we-hid-a-lobotomized-llm-on-hugging-face-to-spread-fake-news/), Jul 9, 2023
- Evan Hubinger et al., [*Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training*](https://arxiv.org/abs/2401.05566), `arXiv:2401.05566`, Jan 2024
- OWASP Top 10 for LLM Applications 2025, `LLM04:2025` (*Data and Model Poisoning*) · Cross-link: [A16 · Agentic supply chain](../04-attack-classes/A16-agentic-supply-chain/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M01 · Evasion & adversarial examples](M01-evasion-adversarial-examples.md) · [📚 Part 5](README.md) · [Next: M03 · Privacy attacks ➡](M03-privacy-attacks.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
