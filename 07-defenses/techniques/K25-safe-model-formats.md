<!-- asp:meta id=K25 level=201 status=draft last_reviewed=2026-11 template=technique -->
# Safe model formats & model signing

> **ASP-K25** · 🟡 201 · Family: supply chain · Maturity: ✅ production · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

**Model weight files should be pure numbers (`float16`/`int4` arrays), never executable bytecode (`M05`, `B12`).** Standard Python `pickle` (`.pkl`, `.pt`, `.bin`) embeds arbitrary function calls that execute immediately upon `load()`, causing reverse shells (`JFrog` 2024 scan) and silent in-memory model hijacks (`Sleepy Pickle`, Jun 2024). Eliminating execution risk requires two clean steps: **store tensors exclusively in data-only formats (`safetensors`)** and **verify cryptographic artifact signatures (`Sigstore` Model Transparency) before loading weights (`Lab L15`, `D14`)**.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Artifact["📦 Downloaded Checkpoint<br/>(.safetensors vs .pt/.pkl)"]:::untrusted --> Gate{"🟨 Model Intake Gate (L15 / D14):<br/>1 · Reject .pkl/.pt/.bin Extensions<br/>2 · Require Inert Header Format (safetensors)<br/>3 · Verify Sigstore Signature & Commit SHA<br/>4 · Disable trust_remote_code"}:::control
    Gate -->|"Signature OK + inert safetensors"| Load["🟩 Zero-Code Memory Map Load"]:::trusted
    Gate -->|"Pickle detected / bad signature"| Deny["🛑 Blocked Safely Before Deserialization"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

## How it works

1. **Enforce `safetensors` / pure-tensor formats at loader policy boundaries (`Lab L15`):** `safetensors` (`github.com/huggingface/safetensors`) starts with a size-prefixed JSON header specifying tensor names, shapes, and byte offsets followed strictly by raw numeric buffers (`no opcodes, no imports, zero pickle VM`). Reject `.pkl`, `.pickle`, `.pt`, `.pth`, `.ckpt`, and `weights_only=False` calls cleanly at policy and CI gates (`D14`).
2. **Restrict legacy loaders defensively (`if migration isn't finished yet`):** Whenever legacy `.pt` weights remain temporarily unavoidable in research sandboxes, verify `torch.load(..., weights_only=True)` (default in modern PyTorch 2.6+) and subclass `pickle.Unpickler` (`find_class` raising `UnpicklingError` cleanly on non-allowlisted globals, `Lab L15`), running inside disposable non-networked containers (`K17`).
3. **Cryptographically sign & verify model provenance (`Sigstore Model Transparency`):** Hash entire model directories (weights + tokenizer + config JSON), sign digests using Sigstore keyless OIDC identity (`github.com/sigstore/model-transparency`), and verify signatures automatically inside your cluster admission controller before mounting weights (`catching typosquats like PoisonGPT /EleuterAI`, `M02`, `D14`).
4. **Disable `trust_remote_code=True` & pin immutable Hugging Face commits:** Never fetch mutable `main` branches cleanly or auto-execute hub `.py` model architectures (`M05`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| **Arbitrary code execution on model load (`RCE`, `M05`, `B12`, `Lab L15`)** (`pickle` `__reduce__` shells) and silent weight monkey-patching via pickle opcodes (`Sleepy Pickle`) | **Weight-level poisoning / behavioral backdoors (`M02`, `Sleeper Agents`)** baked directly into valid floating-point weights *before* a publisher signed the `.safetensors` file (mitigated by dataset provenance & adversarial red-teaming `K29`) |
| Unauthorized checkpoint tampering or hub typosquats (`/EleuterAI`, `PoisonGPT`) when verified against pinned publisher Sigstore identities | Malicious custom Python inference code outside the tensor loader (`e.g. compromised container image` — requires `D14` container signing) |

## Costs & trade-offs

- **One-time migration effort:** Legacy scikit-learn (`joblib`), classic PyTorch checkpoints, and older internal weights must be converted to `safetensors` or `ONNX` (`zero runtime penalty — safetensors even memory-maps faster than pickle!`).
- **Signing workflow integration:** Requires adding a Sigstore signing step at the end of model training pipelines and checking signatures in serving manifests (`D14`).

## Where it comes from

- **Implementations:** Hugging Face [**`safetensors`**](https://github.com/huggingface/safetensors) and OpenSSF / Sigstore [**`model-transparency`**](https://github.com/sigstore/model-transparency).
- **Incidents:** JFrog Hugging Face scan (`Feb 2024`), Trail of Bits *Sleepy Pickle* (`Jun 2024`), and Mithril *PoisonGPT* (`Jul 2023`).

## Related techniques

- [M05 · ML artifact & supply-chain attacks](../../05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) · [B12 · Deserialization never died](../../06-breach-anatomies/B12-deserialization-never-died.md)
- [D14 · AI supply-chain program](../operating/D14-ai-supply-chain-program.md) · **Break-and-Fix lab:** [L15 · Pickle model code execution](../../labs/L15-pickle-model/README.md)

---
[⬅ Back to Part 7B](README.md) · [🏠 Home](../../README.md)
