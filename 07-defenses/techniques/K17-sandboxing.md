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
2. **Reseed snapshot PRNGs cleanly (`Firecracker`, `CRIU`, `Kata`) — without confusing PRNG with ASLR:** Cloned microVM snapshots share identical guest PRNG state and TLS nonces unless clones trigger guest entropy reseeding (`vmgenid` / `virtio-rng`). **Crucially, `vmgenid` only refreshes PRNG state — guest kernel and pre-warmed process ASLR layouts remain frozen from before snapshot capture unless processes re-`execve` post-restore or cold-boot per session.** Note also that `MADV_WIPEONFORK` protects user-space process `fork()` clones, *not* VM snapshot restores; never bake pre-booted secrets or session keys into base snapshots.
3. **Never pass cloud/host secrets inside env vars (`K19`):** Block `169.254.169.254` IMDS and internal VPC RFC1918 ranges at the host firewall (`K18`), and keep production credentials in an outer proxy (`D10`).
4. **Avoid shared internal build proxies for hostile evals (`Hugging Face Jul 2026` lesson):** Cyber or arbitrary untrusted evals must never share mutable internal Artifactory/cache infrastructure with production clusters (`A22`).

### Dev Container, Kubernetes, LLM Serving & GPU watch-outs

- **Dev Containers (`IDE coding agents`):** Disable IDE auto-forwarding of `SSH_AUTH_SOCK` and host git-credential helpers inside agent containers, and **never mount `/var/run/docker.sock`** (mounting the Docker daemon socket grants immediate host root escape).
- **Kubernetes pods, `/proc` & IPC hardening:** Apply `PodSecurityStandards: restricted` (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`), explicitly ban `--pid=host` and `--ipc=host` (`shared /dev/shm for PyTorch DataLoader/NCCL lets co-located pods read/corrupt IPC memory`), restrict `/proc` leakage (`hidepid=2` / Kubernetes `maskedPaths` and non-host procfs), set **`automountServiceAccountToken: false`**, assign an explicit `RuntimeClass` (`gVisor` / `Kata Containers`), mount shared model-weight caches as **`ReadOnlyMany`** (`never ReadWriteMany from untrusted pods`), and enforce default-deny `NetworkPolicy` + egress proxy (`K18`).
- **Production inference-cluster isolation (`A17`, `K25`):** Split multi-node serving IPC cleanly across two planes:
  - **TCP / control-plane RPCs (`ZeroMQ`, `gRPC`, `NCCL_SOCKET_IFNAME` bootstrap, `VLLM_PORT`):** Run in non-`hostNetwork` namespaces isolated by `NetworkPolicy` + TLS/mTLS (disabling pickle serialization over `ZMQ`/`PyNccl`), omit `--trust-remote-code` (`pass --no-trust-remote-code` in `vLLM`), enforce `HF_HUB_OFFLINE=1` + `K18` egress blocking, and keep `/metrics` & LoRA/admin routes off public ingress.
  - **RDMA / InfiniBand / RoCEv2 data planes (`Mooncake`, `NIXL`, `NCCL` GPUDirect):** Standard Kubernetes CNI `NetworkPolicy` does **not** enforce isolation across `hostNetwork: true` pods or secondary `ibverbs` hardware fabrics, and `ibverbs` does not speak SPIFFE mTLS — isolate RDMA traffic via hardware **InfiniBand Partition Keys (`PKeys`)**, dedicated **SR-IOV VFs / RoCE VLANs**, NIC-offloaded IPsec/MACsec, or single-tenant GPU node pools.
- **GPU isolation realities (`CUDA_VISIBLE_DEVICES`, `MPS`, `MIG`, `VFIO` + `CC`):**
  - **`CUDA_VISIBLE_DEVICES`:** Only a spoofable client environment variable — provides zero kernel, driver, or memory isolation.
  - **Time-slicing & NVIDIA `MPS`:** Multiplex compute across shared driver scheduling or a shared `MPS` daemon/fault domain; neither provides a multi-tenant confidentiality boundary (`M04`, `D15`).
  - **NVIDIA `MIG`:** Hardware-partitions SM compute cores and VRAM memory slices and disables cross-GPU NVLink P2P, yet still shares the host GPU driver / GSP firmware plane and requires explicit driver-managed HBM/VRAM scrubbing between tenant teardown.
  - **Strong multi-tenant / high-value weight boundary:** Use full **VFIO / IOMMU** device passthrough paired with **Intel TDX / AMD SEV-SNP** and **NVIDIA H100/B200 Confidential Computing** attestation gating KMS weight decryption.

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
- [S02 · IDE coding agent](../../08-system-design/S02-ide-coding-agent.md) · [S03 · CI coding agent](../../08-system-design/S03-ci-coding-agent.md) · [S14 · Multi-tenant LLM serving platform](../../08-system-design/S14-llm-serving-platform.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K16 · Tool-definition pinning & signing](K16-tool-definition-pinning.md) · [📚 Part 7B](README.md) · [Next: K18 · Egress allowlists, DNS filtering & URL rendering policies ➡](K18-egress-control.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
