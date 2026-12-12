<!-- asp:meta id=K25 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Safe model formats & model signing

> **ASP-K25** · 🟡 201 · Family: supply chain · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Model weight files should be pure numbers (`float16`/`int4` arrays), never executable bytecode (`M05`, `B12`).** Standard Python `pickle` (`.pkl`, `.pt`, `.bin`) embeds arbitrary function calls that execute immediately upon `load()`, causing reverse shells (`JFrog` 2024 scan) and silent in-memory model hijacks (`Sleepy Pickle`, Jun 2024). Eliminating execution risk requires two clean steps: **store tensors exclusively in data-only formats (`safetensors`)** and **verify cryptographic artifact signatures (`Sigstore` Model Transparency) before loading weights (`Lab L15`, `D14`)**.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Artifact["📦 Downloaded Checkpoint<br/>(.safetensors vs .pt/.pkl)"]:::untrusted --> Gate["🟨 Model Intake Gate (L15 / D14):<br/>1 · Reject .pkl/.pt/.bin Extensions<br/>2 · Require Inert Header Format (safetensors)<br/>3 · Verify Sigstore Signature & Commit SHA<br/>4 · Disable trust_remote_code"]:::control
    Gate -->|"Signature OK + inert safetensors"| Load["🟩 Zero-Code Memory Map Load"]:::trusted
    Gate -->|"Pickle detected / bad signature"| Deny["🛑 Blocked Safely Before Deserialization"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

## How it works

1. **Classify formats by four execution-risk tiers (`enforce Tier 1 at intake`):**
   - **Tier 1 · Pure memory-safe numeric arrays (`safetensors`) + safe tokenizer configs:** Size-bounded JSON header + raw buffers, zero opcodes/code execution (`Lab L15`). **Crucially, even `.safetensors` Hub repos ship `tokenizer_config.json` containing Jinja2 `chat_template` strings evaluated by `transformers`/`vLLM` — render chat templates exclusively through `Jinja2 SandboxedEnvironment` (or strict pre-validated template allowlists) to block template injection (`SSTI`, `A06`).**
   - **Tier 2 · Native C++ tensor + metadata containers (`GGUF`):** Avoids Python pickle bytecode, **yet requires C++ parser sandboxing (`memory-corruption risk`) and strict `SandboxedEnvironment` isolation for embedded Jinja2 chat templates**.
   - **Tier 3 · Computation graphs (`ONNX`, TensorFlow SavedModel):** Block arbitrary custom op libraries, Keras `Lambda` layers, and unvalidated `ONNX` **`external_data` file paths (`traversal risk`, `L08`)**.
   - **Tier 4 · Arbitrary bytecode (`pickle`, `.pkl`, `.pt`, `.pth`, `.ckpt`, `joblib`):** Executes VM opcodes on load — reject in `check()` and convert to `safetensors` inside isolated sandboxes.
2. **Treat `weights_only=True` as defense-in-depth & convert inside disposable sandboxes:** Even `torch.load(..., weights_only=True)` (default in modern PyTorch 2.6+) restricts globals via an allowlist that has seen historical bypasses and retains a large C++/Python parser surface. Never convert legacy `.pt` weights to `.safetensors` on production GPU nodes or developer laptops holding credentials — run `.pt -> .safetensors` conversion inside **ephemeral, networkless microVMs (`K17`)**, verify with `pickle.Unpickler` restrictions (`Lab L15`), and sign the resulting `.safetensors` artifact before promotion.
3. **Deliver verified OCI / `initContainer` weights + offline serving lockdown:** Bundle approved weights, tokenizer configs, and manifests into **OCI modelcar artifacts (`ORAS`)** signed with Sigstore (`model-transparency` checking both `--certificate-identity` + `--certificate-oidc-issuer`; verifying Rekor signatures alone accepts any attacker's valid certificate). **Crucially, Kubernetes admission controllers (Kyverno / Sigstore Policy Controller) inspect container image refs in Pod specs ONLY — they cannot intercept runtime downloads executed inside pods via `transformers` / `huggingface_hub` / `aws s3 cp` onto `emptyDir`/PVCs.** Enforce end-to-end delivery by either mounting verified OCI modelcar / CSI volumes, or running a separate **verification `initContainer`** (`holding scoped read-only per-model registry/S3 IAM`) to verify Sigstore signatures and write into a shared volume mounted `ReadOnly` into the serving container, paired with **`HF_HUB_OFFLINE=1`** and `NetworkPolicy` blocking `huggingface.co`/S3 egress (`K18`) on serving pods (zero runtime Hub/bucket tokens).
4. **Disable `trust_remote_code=True` & pin immutable Hugging Face commits:** Never fetch mutable `main` branches or auto-execute hub `.py` model architectures (`M05`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| **Arbitrary code execution on model load (`RCE`, `M05`, `B12`, `Lab L15`)** (`pickle` `__reduce__` shells) and silent weight monkey-patching via pickle opcodes (`Sleepy Pickle`) | **Weight-level poisoning / behavioral backdoors (`M02`, `Sleeper Agents`)** baked directly into valid floating-point weights *before* a publisher signed the `.safetensors` file (mitigated by dataset provenance & adversarial red-teaming `K29`) |
| Unauthorized checkpoint tampering or hub typosquats (`/EleuterAI`, `PoisonGPT`) when verified against pinned publisher Sigstore identities | Malicious custom Python inference code outside the tensor loader (`e.g. compromised container image` — requires `D14` container signing) |

## Costs & trade-offs

- **One-time migration effort:** Legacy scikit-learn (`joblib`), classic PyTorch checkpoints, and older internal weights must be converted to `safetensors` or `ONNX` (`zero runtime penalty — safetensors even memory-maps faster than pickle!`).
- **Signing workflow integration:** Requires adding a Sigstore signing step at the end of model training pipelines and checking signatures in serving manifests (`D14`). Keep root verification policies and artifact bundles **crypto-agile (`F23`)** so long-lived model checkpoints can transition to `ML-DSA` / `SLH-DSA` (`FIPS 204/205`) signatures alongside `SHA-256`/`SHA-384` digests without breaking loader compatibility.

## Where it comes from

- **Implementations:** Hugging Face [**`safetensors`**](https://github.com/huggingface/safetensors) and OpenSSF / Sigstore [**`model-transparency`**](https://github.com/sigstore/model-transparency).
- **Incidents:** JFrog Hugging Face scan (`Feb 2024`), Trail of Bits *Sleepy Pickle* (`Jun 2024`), and Mithril *PoisonGPT* (`Jul 2023`).

## Related techniques

- [M05 · ML artifact & supply-chain attacks](../../05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) · [B12 · Deserialization never died](../../06-breach-anatomies/B12-deserialization-never-died.md)
- [D14 · AI supply-chain program](../operating/D14-ai-supply-chain-program.md) · [F23 · Post-quantum cryptography & AI](../../01-security-fundamentals/F23-post-quantum-cryptography.md) · **Break-and-Fix lab:** [L15 · Pickle model code execution](../../labs/L15-pickle-model/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K24 · Canary tokens & honeytokens](K24-canary-tokens.md) · [📚 Part 7B](README.md) · [Next: K26 · Adversarial training ➡](K26-adversarial-training.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
