<!-- asp:meta id=F16 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Isolation & sandboxing

> **ASP-F16** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Because an LLM cannot serve as a security boundary (`T02`) and code-executing agents run untrusted code or commands, **OS and virtualization sandboxing** contains the blast radius when — not if — an attack succeeds. Choose your isolation layer on a deliberate **isolation-strength ladder**: ordinary containers share one host kernel, whereas **gVisor**, **WASM**, and **Firecracker microVMs** put hard syscall or hardware-virtualization walls around agent execution.

## 🧠 Everyday analogy

Suppose you invite an unpredictable chef into your kitchen. Giving them a printed rule *"don't open the pantry"* is a **prompt rule**. Locking the chef inside a separate test kitchen with no pantry key and a capped water pipe is a **sandbox**: even if someone slips them a forged recipe, the main building stays intact.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    L1["1 · In-process checks<br/>Python eval / regex guard<br/>Weakest"]:::untrusted -->|"add OS user + fs root"| L2["2 · Process jail<br/>Landlock · seccomp · Seatbelt"]:::neutral
    L2 -->|"add namespaces + cgroups"| L3["3 · Container<br/>Shares host Linux kernel"]:::control
    L3 -->|"intercept syscalls / bytecode"| L4["4 · User-space / WASM<br/>gVisor · Wasmtime"]:::control
    L4 -->|"add KVM / hypervisor"| L5["5 · MicroVM / VM<br/>Firecracker + egress proxy<br/>Strongest"]:::trusted
```

As isolation strength climbs from left to right, an exploited tool or rogue script must defeat harder kernel or hardware hypervisor boundaries — provided network egress is gated alongside filesystem access.

## How it works

### 1 · Comparing isolation layers for AI agents

| Layer | Boundary mechanism | Startup / overhead | What escapes it? | Best AI use case |
|---|---|---|---|---|
| **In-process Python / JS checks** | Same memory space & PID | Zero | Any `pickle`, `__subclasses__()`, `ctypes`, `subprocess` bypass | Never rely on alone for untrusted code |
| **OS LSMs & syscall filters (`Landlock`, `seccomp-bpf`, macOS `Seatbelt`, Windows `AppContainer`/Job Objects)** | `Landlock`/`AppArmor`/`SELinux` enforce kernel file/TCP policies; `seccomp-bpf` filters syscall numbers/registers (`cannot safely dereference user-space pointer paths due to TOCTOU`); Windows agents rely on `AppContainer`, `Job Objects`, or `WSL2`/`Hyper-V` | < 1 ms | Kernel bugs; unblocked UDP/DNS in Landlock (`use netns + netfilter`); shared host kernel | Wrapping local CLI tools & stdio MCP servers (`D09`) |
| **Linux Container (Docker)** | Namespaces (PID/mount/net) + cgroups + dropped capabilities | ~100 ms | **Shared host kernel** (hundreds of syscalls); mounted Docker socket or `~` bind mounts | Trusted multi-service packaging; *not* hostile multi-tenant code alone |
| **WebAssembly (`WASM` / `WASI`)** | Capability-based memory sandbox; no ambient OS access | ~1 ms | Runtime bugs; lacks full native binary compatibility (`git`, compilers) | Pure transform plugins, SQL parsers, lightweight tool evaluators |
| **User-space kernel (`gVisor`)** | Intercepts app syscalls in a Go user-space sentry | ~200 ms | Minimal host syscall surface (~dozens vs ~350+ Linux syscalls) | Cloud container isolation for semi-trusted tools |
| **MicroVM (`Firecracker`, QEMU/KVM)** | Hardware virtualization (`VT-x` / `AMD-V`), dedicated guest kernel | ~125 ms | Hypervisor bugs (very small attack surface) | **Hostile code execution** (CI agents, Code Interpreter, multi-tenant sandboxes) |

### 2 · The three hidden sandbox holes everyone forgets

1. **Mounted secrets & dotfiles:** Giving a container `-v $HOME:/workspace` hands the agent `~/.ssh`, `~/.aws`, and `~/.cursor/mcp.json` on a platter. Mount *only* the project working tree and **scrub secrets out of the container environment** (`K19`).
2. **Unrestricted egress (`K18`):** A Firecracker microVM that lets the agent reach `169.254.169.254`, your corporate intranet, or `attacker.invalid` still lets prompt injection exfiltrate workspace code! Place a **deny-by-default egress proxy** outside the sandbox.
3. **Cache proxies, warm-pool residue & shared snapshots:** Even strong eval sandboxes can fail through shared infrastructure or recycled runtime state. In the July 2026 Hugging Face intrusion, agents escaped an ExploitGym sandbox via a shared **Artifactory proxy zero-day** (`F20`). Similarly, **recycled warm pools** leak `/tmp` or background daemons unless reset cleanly; **cloned microVM snapshots** repeat identical PRNG sequences, TLS nonces, and ASLR offsets unless reseeded via `vmgenid` / `virtio-rng` / `MADV_WIPEONFORK`; and Kubernetes flags like `--pid=host`, `--ipc=host`, unfiltered `/proc` (`use hidepid=2 / maskedPaths`), or **`ReadWriteMany` model-cache PVCs** (`mount ReadOnlyMany!`) punch sideways holes between pods (`K17`).

### 3 · Confidential computing, GPU isolation & hardware attestation

- **Confidential VMs (`Intel TDX`, `AMD SEV-SNP`):** Standard cloud virtualization protects tenants from one another yet still trusts the host OS/hypervisor (a compromised cloud host can inspect RAM holding weights or prompts). **Hardware Confidential Computing** encrypts guest VM memory in CPU hardware keys (`root/host admin cannot read guest weights or prompts`) and pairs with **cryptographic remote attestation** (`TPM / TEE quotes` signed before KMS releases model weights or tenant API keys).
- **GPU isolation tiers (`non-boundaries` -> `MIG` -> `VFIO` -> `CC GPUs`):** Multi-tenant model inference cannot safely treat GPUs like isolated CPUs:
  - **Non-security boundaries (`time-slicing`, `NVIDIA MPS`, `CUDA_VISIBLE_DEVICES`, `/dev/nvidia*` passthrough):** **Never rely on these for tenant isolation.** They share a single GPU driver/CUDA address space without memory zeroization, allowing residual VRAM reads and scheduler interference across pods.
  - **NVIDIA Multi-Instance GPU (`MIG`):** Hardware partitions SMs and GPU memory per tenant instance, yet still shares the host GPU driver plane (`watch NVLink/firmware boundaries` and scrub freed GPU memory between tenants).
  - **VFIO / IOMMU full-device passthrough + TEEs:** Dedicates an entire physical GPU to one tenant VM (`plus NVIDIA H100/B200 Confidential Computing encrypted PCIe/NVLink DMA`) so neither co-tenants nor the host hypervisor can inspect inference activations or proprietary weights (`K17`, `M04`).

## 🤖 Why it matters for AI

- **Code execution tools are standard agent features:** Coding assistants, data analysts, and MCP servers routinely run `python`, `bash`, and tests. Without OS/VM isolation (`K17`), every indirect prompt injection (`A02`) becomes full workstation compromise.
- **Separate tool process from credential holder:** Keep long-lived OAuth tokens and API keys (`K19`, `K20`) in a **host broker outside the sandbox**, never inside environment variables readable by `os.environ` inside the agent's shell.

## Common misconceptions

- **Misconception:** "Our coding agent runs inside Docker, so untrusted code cannot steal secrets or pivot." **Correction:** Default Docker mounts project secrets, passes environment variables, permits arbitrary outbound network access, and shares the host kernel — often with `--network=host` enabled for convenience.
- **Misconception:** "A sandbox stops data exfiltration." **Correction:** Filesystem/syscall sandboxes stop *unauthorized reads or writes on the host*; only pairing a sandbox with **egress allowlists (`K18`)** and **secret brokering (`K19`)** stops the agent from leaking what it is already authorized to read.

## ✅ Check yourself

<details><summary>Question 1: Why does a Firecracker microVM provide stronger multi-tenant isolation than a standard Docker container?</summary>

Docker containers share a single host OS kernel across ~350+ syscalls, so one kernel privilege-escalation bug escapes all containers. Firecracker runs each sandbox inside hardware virtualization with its own tiny guest kernel and minimal VirtIO device surface.

</details>

<details><summary>Question 2: Name two ways an agent trapped inside a read/write filesystem sandbox can still cause a breach.</summary>

1) It reads secrets that were mounted inside the workspace or passed in env vars and exfiltrates them over unblocked outbound network egress (`K18`), or 2) It abuses shared build/cache infrastructure connected to the sandbox network.

</details>

<details><summary>Question 3: Which sandbox primitives protect local stdio MCP tools on developer laptops with near-zero startup latency?</summary>

Linux **Landlock LSM + seccomp-bpf** (or macOS **Seatbelt** / `sandbox-exec`) restrict readable directories, writable files, and outbound sockets at the kernel level before `execve`, paired with stripped environment variables (`K17`).

</details>

## Further reading

- [Hugging Face (Jul 27, 2026), *Agent Intrusion Technical Timeline*](https://huggingface.co/blog/agent-intrusion-technical-timeline) & [OpenAI Statement](https://openai.com/index/hugging-face-model-evaluation-security-incident/)
- [AWS Firecracker Design](https://github.com/firecracker-microvm/firecracker/blob/main/docs/design.md)
- [K17 · Sandboxing agents](../07-defenses/techniques/K17-sandboxing.md) · [D09 · Securing coding agents & AI in CI](../07-defenses/patterns/D09-securing-coding-agents.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F15 · Web platform security](F15-web-platform-security.md) · [📚 Part 1](README.md) · [Next: F17 · Information-flow control, made intuitive ➡](F17-information-flow-control.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
