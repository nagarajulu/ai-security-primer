<!-- asp:meta id=K17 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Sandboxing agents

> **ASP-K17** · 🟡 201 · Family: isolation · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Whenever an agent executes shell commands, Python code, browser actions, or third-party MCP subprocesses (`A07`, `A10`, `B05`), assume its process can be hijacked (`T02`).** **Sandboxing** enforces OS and hypervisor-level **blast-radius containment (`F16`)** around every tool runner: even if indirect prompt injection gains arbitrary shell execution (`bash`), an attacker lands inside an **ephemeral, unprivileged container/microVM with read-only base root, minimal workspace mounts, zero host `~/.ssh`/`.env` secrets, and zero ambient internal network reachability**.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Agent["🧠 Hijacked Agent / Untrusted Tool"]:::untrusted -->|"shell / python_repl / MCP stdio"| Box["🟨 Execution Sandbox:<br/>• Rootless Container + Seccomp<br/>• gVisor / Firecracker MicroVM<br/>• macOS Seatbelt / Linux Landlock"]:::control
    Box --> FS["📁 Mounted Single Repo Dir Only<br/>(no ~/.ssh, ~/.aws, protected .git/settings)"]:::trusted
    Box --> NET["🚫 Air-Gapped or Egress Proxy ONLY<br/>(no 169.254.169.254 IMDS, K18)"]:::trusted
    Host["💻 Host Kernel · Other Tenants ·<br/>Prod DBs & Secrets"]:::trusted
```

Notice the isolation rule (`F16`): an effective sandbox assumes **arbitrary execution *inside* the box** and still guarantees nothing outside the box (`host keys`, `neighboring sessions`, `cloud metadata`) can be read or corrupted.

## How it works

### Choosing the right isolation tier for your workload (`F16`)

| Isolation technology | Isolation boundary | Best fit for AI / agents | Watch-outs |
|---|---|---|---|
| **OS syscall/LSM wrappers (`Landlock`/`seccomp-bpf` on Linux, `Seatbelt` on macOS, `AppContainer`/`Job Objects`/`WSL2` on Windows)** | `Landlock` is allowlist-only (`file paths + TCP ports`); `seccomp-bpf` filters syscalls by register value (cannot inspect user-space pointers safely); Windows uses `AppContainer`/`Job Objects` or `Hyper-V` isolation | Local workstation & stdio MCP protection (`block ~/.ssh, allow ./workspace`) | Shares host kernel; `Landlock` TCP-only rules miss UDP/DNS exfil unless paired with `netns + nftables` |
| **Hardened OCI Containers (`Docker --cap-drop=ALL --read-only --network=none`)** | Linux namespaces, cgroups, `seccomp-bpf` | Standard CI/IDE single-tenant workspaces (`S02`, `S03`) | Shared host kernel — unsafe alone against hostile kernel exploits in multi-tenant clouds |
| **User-space kernel (`gVisor runsc`)** | Intercepts & emulates Linux syscalls in memory-safe Go user space | Multi-tenant SaaS code-execution sandboxes (Python data analyst, untrusted MCP hosting) | Moderate syscall overhead for heavy I/O builds |
| **Hardware MicroVMs (`Firecracker`, `Kata`, `Cloud Hypervisor`)** | Independent guest kernel + KVM hardware virtualization per session | Untrusted multi-tenant agent runtimes, cyber evaluations (**ExploitGym-style workloads, `A22`**), remote browser farms (`S06`) | Slightly heavier cold-start (~100ms–500ms) solved via pre-warmed snapshots |

### Mandatory hygiene inside every sandbox (`D09`, `A17`)

1. **Mount only what is needed, truly ephemeral per session:** Destroy writable layers immediately after task finish so Day-1 artifacts don't infect Day-2 runs; mount protected configs (`~/.gitconfig`, `.vscode/settings.json`) read-only or exclude them completely (`L13`). Do **not** confuse a warm-pool sandbox (`pre-booted container recycled between tenants`) with true ephemeral destruction — warm pools leak `/tmp`, background daemons, and env state unless torn down cleanly.
2. **Reseed microVM snapshots on restore (`Firecracker`, `CRIU`, `Kata`):** Cloned pre-warmed microVM snapshots share identical guest PRNG state, TLS nonces, and ASLR layout unless every clone triggers guest entropy reseeding (`vmgenid` / `virtio-rng` / `MADV_WIPEONFORK`) and **never embeds pre-booted credentials or session keys inside the base snapshot**.
3. **Never pass cloud/host secrets inside env vars (`K19`):** Block `169.254.169.254` IMDS and internal VPC RFC1918 ranges at the host firewall (`K18`), and keep production credentials in an outer proxy (`D10`).
4. **Avoid shared internal build proxies for hostile evals (`Hugging Face Jul 2026` lesson):** Cyber or arbitrary untrusted evals must never share mutable internal Artifactory/cache infrastructure with production clusters (`A22`).

### Dev Container, Kubernetes, LLM Serving & GPU watch-outs

- **Dev Containers (`IDE coding agents`):** Disable IDE auto-forwarding of `SSH_AUTH_SOCK` and host git-credential helpers inside agent containers, and **never mount `/var/run/docker.sock`** (mounting the Docker daemon socket grants immediate host root escape).
- **Kubernetes pods, `/proc` & IPC hardening:** Apply `PodSecurityStandards: restricted` (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`), explicitly ban `--pid=host` and `--ipc=host` (`shared /dev/shm for PyTorch DataLoader/NCCL lets co-located pods read/corrupt IPC memory`), restrict `/proc` leakage (`hidepid=2` / Kubernetes `maskedPaths` and non-host procfs), set **`automountServiceAccountToken: false`**, assign an explicit `RuntimeClass` (`gVisor` / `Kata Containers`), mount shared model-weight caches as **`ReadOnlyMany`** (`never ReadWriteMany from untrusted pods`), and enforce default-deny `NetworkPolicy` + egress proxy (`K18`).
- **Production inference-cluster isolation (`A17`):** Isolate `vLLM`, `SGLang`, `TGI`, and `TensorRT-LLM` internal tensor-parallel / disaggregated prefill-decode channels (`ZeroMQ`, `gRPC`, `Mooncake`, `NIXL`, `NCCL`) behind strict `NetworkPolicy` + mTLS, disable runtime LoRA/weight pull APIs and `--trust-remote-code`, and keep `/metrics` & model-control ports off public inference ingress.
- **GPU scheduling is NOT tenant isolation (`CUDA` vs `MIG` vs `VFIO` + `CC`):** **Explicitly treat GPU time-slicing, NVIDIA `MPS`, and `CUDA_VISIBLE_DEVICES` as non-security boundaries** — all three share the same CUDA context/address space and allow cross-tenant VRAM inspection or tampering (`D15`, `M04`). Even `MIG` partitions compute/memory while sharing the host driver plane (`NVLink`/driver caveats) and requires driver support or explicit **VRAM scrubbing** on job teardown. Only **VFIO / IOMMU full-device passthrough** (ideally paired with **Intel TDX / AMD SEV-SNP** and **NVIDIA H100/B200 Confidential Computing** with TPM/TEE attestation gating KMS weight decryption) isolates untrusted multi-tenant inference or high-value weights.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Local `~/.ssh` / `~/.aws` workstation theft (`CVE-2025-53773`, `CurXecute`), cross-workspace tampering, and local privilege persistence (`B05`, `B06`) | Attacks hitting **assets mounted *inside* the sandbox** (the cloned repo files themselves, or external network APIs intentionally permitted through `K18`) |
| Lateral movement into cloud IMDS or sibling customer tenants when paired with microVMs + isolated networking | Semantic misuse of **legitimate authorized tools** granted outside the sandbox (`e.g. calling delete_customer API` — requires `D04`, `D10`) |

## Costs & trade-offs

- **Compute & cold-start budget:** Containers add minimal overhead; gVisor/Firecracker microVMs trade mild CPU/memory and snapshot engineering for strong kernel isolation across hostile multi-tenant traffic.
- **Dev UX parity:** Local Mac/Windows coding agents must map Linux container mounts (`e.g. Dev Containers`) or drop down to OS-native Landlock/Seatbelt sandboxes when tight IDE UI coupling matters.

## Where it comes from

- **Classic origin:** Principle of Least Privilege & Isolation (`Saltzer & Schroeder, 1975`, `F16` sandboxing).
- **Production lessons:** Replit prod DB wipe (`B08`), Nx `s1ngularity` local secret scan (`B06`), and Hugging Face July 2026 ExploitGym Artifactory proxy breakout (`A22`).

## Related techniques

- [F16 · Isolation & sandboxing](../../01-security-fundamentals/F16-isolation-sandboxing.md) · [D09 · Securing coding agents](../patterns/D09-securing-coding-agents.md)
- [K18 · Egress control](K18-egress-control.md) · [K19 · Secret brokering](K19-secret-brokering.md)
- [S02 · IDE coding agent](../../08-system-design/S02-ide-coding-agent.md) · [S03 · CI coding agent](../../08-system-design/S03-ci-coding-agent.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K16 · Tool-definition pinning & signing](K16-tool-definition-pinning.md) · [📚 Part 7B](README.md) · [Next: K18 · Egress allowlists, DNS filtering & URL rendering policies ➡](K18-egress-control.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
