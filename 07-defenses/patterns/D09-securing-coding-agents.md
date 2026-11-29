<!-- asp:meta id=D09 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Securing coding agents & AI in CI

> **ASP-D09** · 🟡 201 · Family: isolation & integrity · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Coding agents blur the line between "reading code" and "executing code" (`P10`, `A10`).** Opening an untrusted GitHub repo in an AI IDE or triggering an AI reviewer on an external pull request puts `.cursor/mcp.json`, `.vscode/settings.json`, `Makefile`s, and test suites directly inside an agent holding terminal and credential access (`B05`, `B06`). Defend coding agents locally and in CI with four invariants: **protected config/dotfile paths, SHA-pinned config integrity checks, zero auto-approve on untrusted inputs, and sandboxed workspaces with short-lived scoped tokens (`K17`, `K20`, `L13`)**.

## The picture

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Repo["🟥 Untrusted Repo / External PR<br/>(.cursor/mcp.json, rules, PR body)"]:::untrusted --> Gate["🟨 Protected Path Deny-List +<br/>Config Hash Integrity Check +<br/>No Auto-Approve (L13 / D06)"]:::control
    Gate -->|"Allowed edits: src/* & tests/* inside container"| Box["🟩 Ephemeral Sandbox (K17)<br/>read-only net / zero host keys"]:::trusted
    Gate -->|"CI Workflow (pull_request)"| Tok["🟩 Minimal Read-Only PR Token<br/>(no prod secrets, F19)"]:::trusted
    Gate -->|"Blocked write to .agent/settings.json"| Stop["🛑 Config Self-Mod Blocked"]:::untrusted
    linkStyle 3 stroke:#cf222e,stroke-width:3px
```

## How it works

### 1 · Protecting coding agents on developer workstations (`S02`, `Lab L13`)

1. **Deny agent writes to execution-control, skill & trust config paths:** Protect `.agent/`, `.agents/skills/`, `.cursor/`, `.vscode/`, `.claude/` (`.claude/agents/`, `settings.json`), `.git/hooks/`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.mcp.json`, `.env*`, and shell rc files at the harness reference-monitor layer **using canonicalized root-relative path checks (`Lab L08`, `Lab L13`)** so indirect injection cannot flip `autoApprove: true` (`CVE-2025-53773`) or create `.cursor/mcp.json` (`CVE-2025-54135`). Treat `PreToolUse` / `PostToolUse` hook inputs (`JSON` / `stdin`) strictly as untrusted data — never pass them to `sh -c` (`CWE-78`).
2. **Verify config SHA-256 integrity before every shell command:** Even if an external script or symlink modifies workspace config out-of-band, hash config paths at startup and re-verify before invoking `run_command` (`Lab L13`).
3. **Keep `autoApprove` disabled & never allow pre-trust network/code hooks:** Never pass `--yolo` or permissive allowlists (`CVE-2025-8217`-style risks, `Gemini CLI` allowlist bypass `B10`), and forbid reading `.claude/settings.json` / `ANTHROPIC_BASE_URL` overrides **before** the human confirms workspace trust (`CVE-2025-59536`, `CVE-2026-21852`).
4. **Separate dev sandboxes from production systems (`B08`) & harden containers:** Containerize local execution (`Dev Containers` with `SSH_AUTH_SOCK`/git-credential forwarding disabled, **zero `/var/run/docker.sock` mounts**, and **no `--pid=host` / `--ipc=host`** — or OS-native `Landlock + netns/nftables` on Linux, `Seatbelt` on macOS, `AppContainer`/`WSL2`/`Hyper-V` on Windows [`K17`](../techniques/K17-sandboxing.md)); keep prod DB credentials & SSH keys out of `~/.env` (`K19`, hardware-back SSH keys via FIDO2 `sk-ed25519`).
5. **Kubernetes CI runners (`A22`, `K17`):** When running AI coding or eval agents on Kubernetes, enforce `PodSecurityStandards: restricted`, **`automountServiceAccountToken: false`**, ban `--ipc=host`/`--pid=host`, harden `/proc` (`hidepid=2` / `maskedPaths`), isolated `RuntimeClass` (`gVisor`/`Kata`), and strict network egress (`K18`).

### 2 · Protecting AI coding & review bots in CI (`S03`, `B06`)

1. **Use `pull_request`, not `pull_request_target`, for untrusted PR code (`F19`):** Unprivileged fork PRs running AI code-review bots must run inside isolated ephemeral jobs with **read-only repository permissions and ZERO release/publishing secrets** (`Nx s1ngularity`, `CVE-2025-10894`, `B06`).
2. **Issue single-job short-lived tokens (`K20`):** Pass OIDC-minted tokens scoped purely to posting PR review comments — never registry publish keys (`npm` / `PyPI`) or org-wide `GITHUB_TOKEN` write scopes.
3. **Strip invisible Unicode from PR diffs & commit bodies (`K22`, `L14`):** Sanitize Trojan Source bidi overrides (`CVE-2021-42574`) and Unicode Tag characters (`U+E0000..U+E007F`) before passing code/comments to CI review LLMs.
4. **Isolate self-hosted runners & `workflow_run` pipelines (`S03`):** Treat self-hosted runners as **single-use hardware microVMs** (`Firecracker` / `Cloud Hypervisor`, or `ARC` pods explicitly pinned to a `Kata`/`Firecracker` hypervisor `RuntimeClass` — never default shared-kernel `runc` containers, `privileged` DinD pods, or persistent VMs where fork jobs leave cron/SSH persistence, `K17`). Enforce instance metadata protection (`IMDSv2 hop-limit=1` or host firewall block on `169.254.169.254`). In privileged downstream `workflow_run` workflows, verify `conclusion == "success"` and branch constraints, extract artifacts with zip-slip / symlink rejection (`never executing scripts or unverified SARIF directly`), and pass PR titles, body text, and filenames exclusively via JSON/environment quoting rather than shell interpolation into `GITHUB_ENV` or `GITHUB_OUTPUT`.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Config self-modification (`CVE-2025-53773`, `CurXecute`, `L13`), hidden `.cursor/rules` takeovers (`A10`), and CI secret theft via fork PR bots (`B06`) | Malicious logic inserted stealthily inside normal source code (`src/auth.py`) that a human reviewer accepts without reading the diff |
| Production DB destruction by rogue dev agents (`B08`) | Supply-chain compromises already trusted inside private internal npm/PyPI registries unless verified via `D14` |

## Costs & trade-offs

- **Local setup convenience:** Running coding agents inside isolated Dev Containers (`K17`) without full ambient `$HOME` credentials takes initial devcontainer ergonomics work, though modern IDEs support native remote-container workflows.
- **Explicit trust boundaries:** Blocking edits to IDE config or CI workflows means developers update `.vscode/` / `.github/workflows/` manually rather than letting agents self-configure environments.

### Developer Ergonomics & Phased Rollout

- **Preserve velocity without `~/.ssh` or `/var/run/docker.sock` mounts:** Never bind-mount host SSH keys or raw Docker daemon sockets (which grant trivial host root escalation) into coding containers. Proxy internal Git fetches through a short-lived HTTPS credential helper, support `testcontainers` via isolated rootless Docker-in-Docker or remote ephemeral test sandboxes, and pair private package mirrors with a `<24h` vetted fast-lane onboarding SLA (`D14`) so engineers never bypass guardrails to ship hotfixes.
- **Phased adoption (`S02`, `S03`):** Start with **Day-1 MDM-managed IDE settings** (disabling org `autoApprove`/YOLO flags, enforcing Workspace Trust prompts, and pinning approved MCP lists) paired with **Git `CODEOWNERS` + `K22` CI checks + secret scanning (`K19`)** (`MDM manages IDE flags rather than making local git-tracked repo configs OS-read-only`); land **OS-level filesystem and credential isolation at Day 30** via pre-built Dev Containers or OS `Seatbelt`/`Landlock` sandboxes + private mirror proxy, and enforce signed commits, SoD CI branch protection, and hypervisor microVM runners by Day 90 (`ASP-X07`).

## Where it comes from

- **2025–2026 CVEs & incidents:** GitHub Copilot YOLO mode (`CVE-2025-53773`), Cursor CurXecute (`CVE-2025-54135`), Claude Code project-config flaws (`CVE-2025-59536`, `CVE-2026-21852`), Gemini CLI allowlist bypass (`Tracebit`), Replit prod DB wipe (`Jul 2025`), and Nx `s1ngularity` (`CVE-2025-10894`).

## Related techniques

- [P10 · Coding agents & the SDLC](../../02-how-ai-and-agents-work/P10-coding-agents-and-sdlc.md) · [A10 · Agent config tampering](../../04-attack-classes/A10-agent-config-tampering/README.md) · [B05 · Agent edits own guardrails](../../06-breach-anatomies/B05-agent-edits-own-guardrails.md)
- [K17 · Sandboxing](../techniques/K17-sandboxing.md) · [S02 · IDE coding agent](../../08-system-design/S02-ide-coding-agent.md) · [S03 · CI coding agent](../../08-system-design/S03-ci-coding-agent.md)
- **Break-and-Fix lab:** [L13 · The agent edits its own config](../../labs/L13-config-self-modification/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D08 · Securing RAG & memory](D08-securing-rag-and-memory.md) · [📚 Part 7A](README.md) · [Next: D10 · Agent identity & authorization ➡](D10-agent-identity.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
