<!-- asp:meta id=S14 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design a multi-tenant self-hosted LLM inference & LoRA serving platform

> **ASP-S14** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An enterprise multi-tenant self-hosted LLM platform running `vLLM`, `SGLang`, or `TGI` behind an AI gateway (`LiteLLM` / Envoy AI Gateway) on shared GPU clusters must:

1. Serve base foundation weights alongside tenant-specific `LoRA` / `SFT` adapters over a shared multi-tenant cluster while preserving strict cross-tenant isolation (`chat`, `completions`, `embeddings`).
2. Pull approved model artifacts and custom chat/tokenizer templates safely into cluster GPUs without arbitrary `pickle`, Jinja2 `SSTI`, or Hugging Face Hub egress exposure (`K25`, `D14`).
3. Maintain high token-per-second throughput (`paged KV-cache prefix reuse`, speculative decoding, disaggregated prefill/decode over high-speed interconnects) without timing side channels, KV-cache bleed, or cross-tenant GPU memory leakage (`A17`, `K17`, `D15`).

## Step 2 · Assets & data

| Asset / boundary | Confidentiality | Integrity | Why |
|---|---|---|---|
| Base weights, fine-tuned checkpoints & tenant `LoRA` adapters | **Confidential (IP & Tenant PII)** | **Critical** | Weight tampering embeds backdoors or poisons `SFT` safety alignment (`A06`, `K25`); proprietary `LoRA` adapters reveal fine-tuning corpora |
| Prefix-cached KV blocks & disaggregated `KV` transfer buffers | **Confidential (Per-Tenant)** | High | Shared `radix`/paged KV prefix caches allow cross-tenant timing probes or cross-tenant prefix hijack when `cache_salt` is shared or spoofed (`A17`, `D15`) |
| GPU VRAM, Unified Virtual Memory & inference process memory (`fork()`) | **Restricted (Per-Tenant)** | Critical | Logical isolation (`CUDA_VISIBLE_DEVICES`, MPS) leaves cross-tenant GPU faults and host PRNG / `fork()` copies exposed without hardware boundaries (`K17`) |
| Inference gateway admin / worker ports (`vLLM` `--api-key`, ZeroMQ, NIXL/UCX) | Internal | **Critical** | Unauthenticated `/v1/models` enumeration, arbitrary dynamic LoRA loads, or exposed ZeroMQ/TCP worker sockets allow RCE across nodes (`A17`) |
| Chat templates (`tokenizer_config.json`), model code (`modeling_*.py`) & telemetry | Internal | **Critical** | Client/model `Jinja2` SSTI, unpinned `trust_remote_code`, or unlogged tenant attribution enables pre-auth RCE and blocks `D13`/`D16` auditability |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Tenants["🟥 Tenant A / Tenant B API Calls<br/>('cache_salt + model=lora_other')"]:::untrusted --> GW["🧠 Thin Proxy<br/>(Pass-through Headers · Shared Key)"]:::neutral
    HF["🟥 Mutable Hub Pull at Boot<br/>(trust_remote_code · Unverified Pickle)"]:::untrusted --> Engine["🖥️ Shared GPU vLLM Workers<br/>(CUDA MPS · Global Prefix Cache · Root RoCE)"]:::neutral
    Secrets["🟪 Tenant A Prompts · SFT Weights · KV Blocks"]:::secret --> Engine
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
```

Letting worker pods fetch unpinned weights directly at startup, allowing callers to select any loaded `LoRA` adapter or supply `cache_salt` headers, and multiplexing tenants on shared GPU MPS slices with global KV prefix reuse breaks confidentiality, integrity, and blast-radius containment on the first request (`A17`, `K17`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Arbitrary code execution during model or template load (`Tampering`) | `trust_remote_code`, legacy `pickle` weights, or un-sandboxed `Jinja2` `chat_template` triggers RCE on GPU pods (`A17`, `K25`) | Critical / High |
| Cross-tenant adapter invocation & model inventory leak (`Elevation / Info Disclosure`) | Tenant B passes Tenant A's `model="tenant-a-lora"` or calls shared `/v1/models`, bypassing proxy ACLs (`A17`) | High / High |
| Cross-tenant KV prefix side-channel & GPU memory bleed (`Info Disclosure`) | Global prefix caching shares KV blocks across tenants (`cache_salt` spoofed) or `MPS`/unwiped VRAM leaks prior activations (`K17`, `D15`) | High / High |
| Cluster lateral movement across control or RDMA fabric (`Tampering / Elevation`) | Unauthenticated ZeroMQ/NCCL/UCX worker sockets or flat InfiniBand/RoCE fabric lets one worker inspect peer GPU KV buffers (`A17`, `K17`) | Critical / Medium |
| Post-SFT safety degradation & silent shadow weights (`Tampering`) | Fine-tuning/LoRA merge erodes refusal boundaries (`A06`) and deploys without `K29` safety evals or `D16` provenance (`D14`) | High / High |

### Hardened architecture overview

Enforce static tenant-scoped model/LoRA routing and server-injected `cache_salt` at an `mTLS` AI gateway (`S04`/`D15`), load Sigstore-verified `safetensors` artifacts offline via read-only OCI modelcar / `initContainer` staging (`K25`, `D14`) with `--no-trust-remote-code` and `Jinja2 SandboxedEnvironment`, isolate GPU compute per sensitivity tier using `MIG` or `VFIO` + Confidential Computing (`TDX`/`SEV-SNP`/`H100+ CC`, `K17`), segregate TCP `mTLS` control traffic from hardware-partitioned `RDMA`/`InfiniBand PKeys`, and gate every `LoRA`/post-`SFT` adapter behind `K29` safety promotion (`ASP-X07`) and `D13` tenant/model kill switches.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Caller["🟥 Tenant Requests + JWT/mTLS"]:::untrusted --> GW["🟨 AI Gateway & Policy Plane<br/>(Tenant, Allowed Models) ACL · Overwrite cache_salt"]:::control
    Reg["🟦 Signed OCI Modelcar Registry<br/>(Sigstore · safetensors · K29 Promoted)"]:::trusted -->|"initContainer Read-Only<br/>HF_HUB_OFFLINE=1"| Worker["🟨 Hardened Inference Pod<br/>(--no-trust-remote-code · Jinja2 Sandbox)"]:::control
    GW -->|"TCP mTLS + Filtered /v1/models"| Worker
    Worker -->|"VFIO + TDX/SEV-SNP/CC or MIG<br/>Static --lora-modules · IB PKeys"| GPU["🟪 Isolated Tenant GPU & KV Pool"]:::secret
    GW & Worker --> SOC["🟦 D13 Kill Switch + K30 Audit"]:::trusted
```

### Controls by layer (`A17`, `K17`, `K25`, `K29`, `D13`, `D14`, `D15`, `D16`)

| Layer & Threats | Hardened Control |
|---|---|
| **Ingress ACLs, `/v1/models` & Static `LoRA` Tenancy (`Threat 2`)** | Enforce gateway `(tenant_id, allowed_models)` maps (`A17`); return tenant-filtered `/v1/models`; disable dynamic runtime LoRA APIs (`VLLM_ALLOW_RUNTIME_LORA_UPDATING=0`) in production and mount only pre-declared `--lora-modules` matching the pod's tenant tier. |
| **Offline Signed Artifacts & Safe Loaders (`Threat 1`)** | Deliver Sigstore-verified `safetensors` (`K25`, `D14`) via read-only OCI `modelcar` / `initContainer` stage (`serving Pods carry zero external Hub egress and HF_HUB_OFFLINE=1`); explicitly set `--no-trust-remote-code` (`VLLM_TRUST_REMOTE_CODE=0`) and parse templates exclusively inside `Jinja2 SandboxedEnvironment`. |
| **Gateway-Stamped `cache_salt` & KV Isolation (`Threat 3`)** | Strip and **unconditionally overwrite** `cache_salt` / `prompt_cache_key` at the gateway with a server-derived `HMAC(cluster_secret, tenant_id)` (`D15`, `S04`); for Tier-A regulated tenants, disable cross-request shared prefix caching (`--no-enable-prefix-caching`) and flush KV pages on tenant reassignment. |
| **GPU, Process & Network Fabric Isolation (`Threats 3, 4`)** | Ban bare `CUDA_VISIBLE_DEVICES` and shared `CUDA MPS` across tenants (`K17`); require hardware `MIG` slices (Standard) or `VFIO` GPU passthrough inside `Intel TDX / AMD SEV-SNP` Confidential VMs (`NVIDIA CC`) for Tier-A regulated tenants; set `MADV_WIPEONFORK` on engine `fork()` paths; isolate TCP control (`mTLS` + `NetworkPolicy`) separately from hardware-isolated `RDMA` (`InfiniBand PKeys` / SR-IOV VFs). |
| **Post-`SFT`/`LoRA` `K29` Promotion & `D13` Governance (`Threat 5`)** | Require `K29` safety & robustness re-evaluation (against base baseline `delta ASR`) plus signed `CycloneDX` AI BOM (`D14`, `D16`) and `ASP-X07` release sign-off before registering any `SFT` checkpoint or `LoRA` adapter; wire `D13` circuit breakers to evict compromised adapters (`<= 5m`) and isolate tenant namespaces (`<= 15m`). |

## Step 6 · Residual risk & trade-offs

- **Dedicated MIG/CC capacity vs. pooled prefix efficiency:** Disabling cross-tenant prefix caching (`--no-enable-prefix-caching`) or dedicating `VFIO+CC` / `MIG` slices for Tier-A regulated tenants reduces GPU consolidation density and first-token cache hit rates compared to shared pools, trading `15–35%` raw compute margin for elimination of cross-tenant KV timing channels and VRAM cold-boot exposure (`K17`, `D15`).
- **Pre-declared `--lora-modules` vs. dynamic on-demand adapters:** Disabling dynamic runtime `LoRA` loading requires blue/green pod rollout or dedicated multi-LoRA tenant pools to onboard new adapters, preventing unvetted URL-loaded weights and `pickle` execution (`A17`, `K25`).

</details>

## Hard edge cases & design trade-offs

1. **Multi-node disaggregated prefill/decode & `RDMA` fabrics (`NIXL` / `UCX`):** Disaggregated architectures stream live `KV` tensors between prefill and decode workers at `400Gb/s`. Standard Kubernetes `NetworkPolicy` covers TCP/UDP CNI paths (`mTLS` control/API traffic) but **not raw `InfiniBand`/`RoCE` verbs** (`K17`) — assign separate `InfiniBand PKeys` or `SR-IOV` Virtual Functions per sensitivity zone and prohibit multi-tenant physical hosts without hardware IOMMU/CC isolation.
2. **Engine worker `fork()` & token sampler PRNG state:** Pre-forked worker pools sharing PyTorch/NumPy host state can leak deterministic PRNG sequences or crypto nonces across forked children unless `MADV_WIPEONFORK` and per-worker post-fork reseeding (`os.getpid()` + OS CSPRNG + VM `vmgenid`) are enforced (`K17`).
3. **Emergency weight/adapter quarantine & regulatory traceability (`D13`, `D16`):** When a poisoned `LoRA` adapter or upstream CVE (`PyTorch CVE-2025-32434` class loader bug) hits production, platform teams need immutable digest-to-pod inventory (`D14`, `D16`) to cordon serving pools and roll back within `D13` Tier-A SLAs (`<= 15m`) without taking down unaffected base models.
4. **Post-quantum transport & GPU Root-of-Trust agility (`F23`):** Protect long-retention fine-tuning corpora and weight pulls with hybrid `X25519MLKEM768` TLS ([`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/)), and verify multi-year GPU/HSM hardware Root-of-Trust roadmaps for `ML-DSA` / `SLH-DSA` attestation readiness ahead of `NIST IR 8547` (`2030`) deadlines.

## Further reading

- [A17 · Insecure default inference infrastructure](../04-attack-classes/A17-insecure-default-infrastructure/README.md) · [F23 · Post-quantum cryptography & AI](../01-security-fundamentals/F23-post-quantum-cryptography.md) · [K17 · Sandboxing & isolation](../07-defenses/techniques/K17-sandboxing.md) · [K25 · Safe model formats](../07-defenses/techniques/K25-safe-model-formats.md)
- [D13 · Detection & incident response](../07-defenses/operating/D13-detection-and-ir.md) · [D14 · AI supply chain security](../07-defenses/operating/D14-ai-supply-chain-program.md) · [D15 · Data governance & privacy](../07-defenses/operating/D15-data-governance.md) · [D16 · Standards & regulation map](../07-defenses/operating/D16-standards-map.md)
- [S04 · Enterprise RAG & multi-tenant knowledge](S04-enterprise-rag.md) · [ASP-X07 · AI launch governance](../09-practice/ai-launch-governance.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S13 · Design an agentic commerce & checkout agent](S13-agentic-commerce-agent.md) · [📚 Part 8](README.md) · [Next: X01 · Agent builder security checklist ➡](../09-practice/agent-builder-checklist.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
