<!-- asp:meta id=M04 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Model theft & extraction

> **ASP-M04** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Model theft (extraction)** steals either **a functional copy** of a proprietary model via black-box API queries (**equation-solving, distillation theft, or architectural side-channels** as in `Carlini et al., Mar 2024`) or **the actual weight files directly** via compromised inference servers, notebooks, and exposed storage (`A14`, `A17`). Because distillation against commercial APIs bypasses millions of dollars in compute and curation, and subtle API outputs (`logprobs`, logit biases) expose architectural internals, defend inference endpoints by **restricting raw `logprobs`/logit outputs, watermarking outputs, rate-limiting queries ([K23](../07-defenses/techniques/K23-budgets-loop-breakers.md)), and protecting model artifacts ([D14](../07-defenses/operating/D14-ai-supply-chain-program.md))**.

## 🧠 Everyday analogy

Imagine guarding a secret recipe by locking away the written formula (`weights`) while opening a tasting window where customers can ask unlimited questions about exact ingredient balances. Two ways to steal it: pick the kitchen back door (**weight theft**), or order systematically varied dishes and measure tiny flavor scores until you reconstruct the chef's exact proportions (**black-box extraction**).

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk["⬛ Competitor / Adversary"]:::attacker -->|"High-volume queries +<br/>logit-bias / logprobs probes"| API["🟨 Hide Full Logprobs +<br/>Per-Tenant Rate Limits +<br/>API Audit (K23)"]:::control
    Atk -->|"SSRF / exposed bucket / RCE (A17)"| Store["🟪 Proprietary Weights Checkpoint"]:::secret
    API -->|"Without limits: clone surrogate or recover dimensions"| Clone["💥 Distilled Surrogate /<br/>Hidden Dim Leaked"]:::untrusted
    API -->|"Bounded outputs + rate caps"| Safe["🟩 Normal API Service"]:::trusted
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

## How it works

1. **Classic query/equation extraction (`Tramèr et al., USENIX Security 2016`):** By submitting strategically chosen inputs and observing confidence scores or top labels, attackers fit linear, decision-tree, or neural surrogates matching target boundaries closely across modest query budgets.
2. **Distillation theft against LLMs (`CoT` & instruction cloning):** Sending systematic diverse prompts (`Chain-of-Thought` reasoning traces, `<think>` trajectories, curated benchmark tasks) to a frontier API and fine-tuning smaller open weights directly on its reasoning outputs replicates domain capability at minimal cost (`avoid exposing raw reasoning_content when IP protection matters`).
3. **Production hidden-dim & last-layer projection theft (`Carlini et al., arXiv:2403.06634`, Mar 2024):** Showed two distinct API oracle techniques against commercial LMs: **`top-k logprobs` alone** act as a singular-value decomposition (`SVD`) oracle revealing the model's exact **hidden embedding dimension and final output projection subspace (up to linear/affine symmetry)**, while configurable **`logit_bias` + logprobs** allow targeted **exact row-by-row recovery** of vocabulary projection vectors even under narrower output limits.
4. **Cross-tenant KV/prefix-cache side channels (`D15`, `F17`):** Sharing prompt-prefix KV cache blocks (`vLLM APC`, `SGLang RadixAttention`) across tenants turns latency or eviction timing (and quantized KV boundary noise) into a side channel probing sensitive system prompts or RAG tokens (`isolate KV blocks via per-tenant cache_salt or dedicated ACL prefill pools`).
5. **Direct weight exfiltration (`A14`, `A17`):** In real incidents (`ShadowRay`, exposed cloud buckets/SAS tokens, compromised Triton/Ray clusters), attackers skip queries entirely and download raw `.safetensors`/weights files directly from misconfigured inference hosts or CI storage (`protect GPU weights via TEEs / NVIDIA Confidential Computing`, `F16`).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** API scraping / oracle side-channels — where overly rich diagnostic telemetry (verbose probability vectors, unconstrained query rates) leaks proprietary intellectual property.
- **Why it matters for AI & agents:** Once an adversary clones a surrogate model (`M_clone`), two risks multiply: IP loss **and** white-box **transferable adversarial evasion (`M01`)** computed offline against `M_clone` and replayed against your live guardrails.

## Common misconceptions

- **"We hid weights inside our API, so nobody knows our architecture or weights."** → False. `Carlini et al. (2024)` showed `top-k logprobs` alone act as an `SVD` oracle recovering hidden dimensions and projection subspaces (up to linear symmetry), while `logit_bias` lets attackers extract exact projection rows.
- **"Top-1 text-only endpoints prevent extraction completely."** → False. Top-1 text outputs remove continuous logprobs (raising extraction cost substantially), yet large-scale `Chain-of-Thought` reasoning distillation (`reasoning_content` / final text) still extracts strong behavioral surrogates unless monitored and rate-limited (`K23`).
- **"Model theft is purely an IP issue, not a security breach."** → False. Extracted surrogates double as offline white-box testbeds for crafting transferable prompt-injection and classifier bypasses (`M01`).

## ✅ Check yourself

<details><summary>Question 1: Which two API features enabled `Carlini et al. (2024)` to recover production LM projection dimensions?</summary>

Combining configurable `logit_bias` queries with returned log-probability outputs (`top-k logprobs`) let researchers compute linear subspaces directly over API responses (`arXiv:2403.06634`).

</details>

<details><summary>Question 2: How does an extracted surrogate degrade downstream security even if you don't care about IP?</summary>

Because adversarial attacks (`M01`, classifier bypasses) often **transfer** from surrogate models to the target model, an adversary with a faithful surrogate can iterate thousands of adversarial evasion probes offline completely undetected.

</details>

<details><summary>Question 3: In practice, how are weights most frequently stolen from AI teams?</summary>

Direct infrastructure compromise (`A17`, `B13`) — exposed cloud storage buckets, stolen SAS tokens, unauthenticated Ray/Triton clusters, or compromised developer workstations rather than slow black-box optimization.

</details>

## Framework mapping

| Framework | ID |
|---|---|
| MITRE ATLAS | `AML.T0024` (Exfiltration via AI Inference API), `AML.T0044` (Full AI Model Access) |
| NIST AI 100-2 E2025 | Privacy / IP Theft |

## Further reading

- Nicholas Carlini et al., [*Stealing Part of a Production Language Model*](https://arxiv.org/abs/2403.06634), `arXiv:2403.06634`, Mar 11, 2024
- Florian Tramèr et al., *Stealing Machine Learning Models via Prediction APIs*, USENIX Security 2016
- Cross-links: [K23 · Budgets & rate limits](../07-defenses/techniques/K23-budgets-loop-breakers.md) · [A17 · Insecure defaults](../04-attack-classes/A17-insecure-default-infrastructure/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M03 · Privacy attacks](M03-privacy-attacks.md) · [📚 Part 5](README.md) · [Next: M05 · ML artifact & supply-chain attacks ➡](M05-ml-artifact-supply-chain.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
