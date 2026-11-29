<!-- asp:meta id=M05 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# ML artifact & supply-chain attacks

> **ASP-M05** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Loading a legacy PyTorch `.pt` / `.bin` / `.pkl` file is not "reading model weights" — it executes arbitrary Python bytecode via `pickle` (`__reduce__`) before a single tensor reaches your GPU.** In the wild, JFrog documented roughly **100** malicious Hugging Face pickle models (including `baller423` reverse shells), while Trail of Bits (**Sleepy Pickle**) showed silent pickle payloads that tamper with loaded model behavior in memory without spawning shells. Eliminate loader execution by **banning `pickle` in favor of inert tensor formats ([K25 `safetensors`](../07-defenses/techniques/K25-safe-model-formats.md))**, **verifying model signatures**, and testing defenses in **[Lab L15](../labs/L15-pickle-model/README.md)**.

## 🧠 Everyday analogy

Imagine buying a printed book whose binding contains a concealed mechanism that starts running household power tools inside your workshop the moment you open the cover — **before you read word one**. Pure tensor formats like `safetensors` contain *strictly inert ink on pages* (offset headers + raw numbers), whereas Python `pickle` files are **executable stack-VM programs disguised as data checkpoints**.

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Hub["🌐 Public Hub / Shared Bucket<br/>(.pkl / .pt / LoRA / notebook)"]:::untrusted --> Gate["🟨 Reject Pickle Formats +<br/>Enforce safetensors + Signature<br/>(K25 / D14 / L15)"]:::control
    Gate -->|"Without gate: pickle.load() executes __reduce__"| RCE["💥 Arbitrary Host Code Exec /<br/>In-Memory Weight Mutation<br/>(Sleepy Pickle)"]:::untrusted
    Gate -->|"Inert tensor file + verified signature"| Safe["🟩 Safe Model Inference"]:::trusted
    linkStyle 1 stroke:#cf222e,stroke-width:3px
```

## How it works

1. **`pickle` / `torch.load(..., weights_only=False)` code execution:** Python's `pickle` VM resolves module imports (`GLOBAL` / `STACK_GLOBAL`) and invokes `__reduce__()` callables immediately during deserialization (`M05`, `B12`).
2. **Active malicious hub models (`JFrog`, Feb 2024):** Scanning public Hugging Face repositories surfaced ~100 genuinely malicious pickle checkpoints delivering reverse shells (`baller423`) to data-science workstations on load.
3. **In-memory weight & logic surgery (`Sleepy Pickle`, Trail of Bits, Jun 2024):** Boyan Milanov showed deserialization payloads modifying loaded PyTorch modules directly inside Python memory — altering model outputs silently without spawning external OS child processes.
4. **Format-tier risks beyond `pickle` (`tokenizer_config.json` `chat_template`, `GGUF`, `ONNX`, `trust_remote_code=True`):** Migrating off `.pkl`/`.pt` does not remove every loader risk (`K25`) — **even `safetensors` Hub repos ship `tokenizer_config.json` with Jinja2 `chat_template` strings (`SSTI` unless rendered with `SandboxedEnvironment`)**, legacy `.pt -> .safetensors` converters still execute pickle inside whichever CI node runs conversion (`isolate in networkless microVMs`), `GGUF` carries native C++ parser surface, `ONNX` graphs can abuse `external_data` paths or custom operators, and Hugging Face repos running `trust_remote_code=True` or unverified LoRAs execute host Python directly (`D14`).
5. **Why `weights_only=True` is defense-in-depth only:** Modern PyTorch's `weights_only=True` restricts deserialized globals via an allowlist, yet historical allowlist/parser bypasses keep `safetensors` + pinned `Jinja2 SandboxedEnvironment` + admission signature checks mandatory in production (`K25`).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Classic **insecure deserialization** (`Java ObjectInputStream`, `YAML !!python/object`, `F12` / `A06`) revisited inside Python ML hubs and training pipelines (`B12`).
- **Why it matters for AI & agents:** Coding agents, inference services, and fine-tuning runners frequently download community checkpoints or adapters directly onto nodes holding cloud IAM tokens and customer corpora (`D14`).

## Common misconceptions

- **"Static pickle opcode scanners catch everything safely."** → False. Custom gadget chains and dynamic Python attribute access regularly bypass scanner blocklists (`Sleepy Pickle`); switching serialization to **inert data formats (`safetensors`)** fixes the root cause (`K25`).
- **"Only base LLM checkpoints carry pickle payloads."** → False. Tiny LoRA adapters, tokenizer pickles, scikit-learn `joblib` exports, and `.npy` files loaded with `allow_pickle=True` execute identical arbitrary code.
- **"Running inside a container makes unsafe pickle loading harmless."** → False. Containers often still hold cloud credentials, API keys, NFS shares, and internal network reachability unless hardened (`K17`) — eliminate execution at load time first (`L15`).

## ✅ Check yourself

<details><summary>Question 1: Why does `safetensors` prevent `pickle` deserialization attacks structurally (`K25`)?</summary>

A `safetensors` file encodes only a size-bounded JSON header describing tensor metadata (dtype, shape, byte offsets) followed by raw numeric buffers; loading never executes bytecode or imports arbitrary modules (`L15`).

</details>

<details><summary>Question 2: How did Trail of Bits' *Sleepy Pickle* (Jun 2024) evade basic child-process shell monitoring?</summary>

Instead of invoking `os.system` or spawning `/bin/sh`, Sleepy Pickle mutated PyTorch model state inside the host Python process during deserialization, altering inference behavior quietly without triggering shell-spawn alerts (`B12`).

</details>

<details><summary>Question 3: Which configuration habits must ML platforms eliminate across model hubs (`D14`)?</summary>

Eliminate `.pkl`/`.pt` deserialization in production loaders (`weights_only=False` or `pickle.load`), reject unpinned mutable branches in favor of immutable SHA pins + **Sigstore signatures (`K25`)**, and block `trust_remote_code=True` by default.

</details>

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` (Supply Chain) |
| MITRE ATLAS | `AML.T0010` (ML Supply Chain Compromise), `AML.T0018` (Manipulate AI Model) |
| NIST AI 100-2 E2025 | Supply Chain / Poisoning |

## Further reading

- JFrog Security Research, [*Data Scientists Targeted by Malicious Hugging Face ML Models with Silent Backdoor*](https://jfrog.com/blog/data-scientists-targeted-by-malicious-hugging-face-ml-models-with-silent-backdoor/), Feb 27, 2024
- Boyan Milanov / Trail of Bits, [*Exploiting ML Models with Pickle File Attacks (Sleepy Pickle)*](https://blog.trailofbits.com/2024/06/11/exploiting-ml-models-with-pickle-file-attacks-part-1/), Jun 11, 2024
- **Break-and-Fix lab:** [L15 · Pickle model code execution](../labs/L15-pickle-model/README.md) · **Breach anatomy:** [B12 · Deserialization never died](../06-breach-anatomies/B12-deserialization-never-died.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: M04 · Model theft & extraction](M04-model-theft-extraction.md) · [📚 Part 5](README.md) · [Next: M06 · Robustness & privacy defenses (overview) ➡](M06-robustness-privacy-defenses.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
