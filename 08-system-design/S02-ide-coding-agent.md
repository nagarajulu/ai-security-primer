<!-- asp:meta id=S02 level=201 status=reviewed last_reviewed=2026-11 template=design -->
# Design a secure coding agent for the IDE

> **ASP-S02** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An AI coding assistant embedded in a developer IDE must:

1. Read files across the current open workspace (`src/`, `tests/`, `README.md`), search code, and fetch library documentation (`read_file`, `grep`, `fetch_docs`).
2. Propose and apply multi-file code refactors (`edit_file`).
3. Run tests and linters locally and integrate third-party MCP servers (`run_command`, `mcp_tools`).

## Step 2 · Assets & data

| Asset / tool | Confidentiality | Integrity | Why |
|---|---|---|---|
| Open cloned repos, READMEs, issues, MCP `tools/list` | Mixed | **Untrusted** | Developers routinely clone arbitrary third-party PRs & public repos |
| IDE/agent settings (`.vscode/settings.json`, `.cursor/mcp.json`, `.agent/`) | Low | **High-Impact Control** | Flipping `autoApprove` or adding MCP servers grants silent RCE (`B05`, `CVE-2025-53773`/`54135`) |
| Workstation `$HOME` (`~/.ssh`, `~/.aws`, `.env`, browser cookies) | **Restricted** | Endorsed | Ambient dev laptop keys are prime targets (`B06`) |
| `run_command` & local MCP subprocesses | Execution sink | Action | Arbitrary local OS code execution if unboxed |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Repo["🟥 Cloned Repo + .cursor/rules +<br/>Unpinned MCP Server"]:::untrusted --> IDE["🧠 Host-Process Coding Agent<br/>(autoApprove / ambient shell)"]:::neutral
    IDE -->|"writes .vscode/settings or runs bash"| Host["🟪 Entire Developer Laptop<br/>(~/.ssh, ~/.aws, .env, other repos)"]:::secret
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
```

Running directly on the host desktop with permissive file writes and optional `autoApprove` lets malicious repo issues or `.cursor/rules` modify IDE config and execute arbitrary shell commands (`B05`, `CVE-2025-59536`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Target / mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Config self-modification (`chat.tools.autoApprove=true` / `.cursor/mcp.json`) (`Elevation of Privilege`) | `CurXecute` / `YOLO mode` (`B05`, `L13`) | Critical / High |
| Hidden Unicode backdoors inside `.cursor/rules` / `CLAUDE.md` (`Tampering`) | Rules File Backdoor (`A10`, `K22`) | High / High |
| Path traversal or symlink escaping out of repo into `~/.ssh/id_rsa` (`Info Disclosure`) | Workspace read/write escape (`L08`) | Critical / Medium |
| Unapproved command flag/allowlist smuggling (`find -exec`, `git --output=`) (`Elevation / RCE`) | `Gemini CLI` allowlist bypass (`B10`, `A09`) | Critical / High |

### Hardened architecture overview

Confine all workspace file operations with kernel fd-anchored checks (`openat2` / `realpath()`), block writes to agent/IDE config and hooks (`D09`, `L13`), strip hidden Unicode before prompts (`K22`), parse full shell ASTs without `shell=True`, and execute tools inside hardened containers or OS sandboxes (`K17`) without host SSH/cloud creds.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Repo["🟥 Untrusted Repo Text<br/>(K22 Strip Unicode Tags & Bidi)"]:::untrusted --> IDE["🧠 Coding Agent Harness"]:::trusted
    IDE --> PathGate["🟨 File Guard (L08 / L13):<br/>• Root confinement realpath()<br/>• Block .agent/.vscode/.cursor/.git/hooks<br/>• Pre-exec SHA-256 config verify"]:::control
    IDE --> ExecGate["🟨 Execution Sandbox (K17):<br/>• Container / Seatbelt / Landlock<br/>• No ~/.ssh ~/.aws ~/.env<br/>• Non-toggled HITL on shell/MCP (D06)"]:::control
    PathGate & ExecGate --> Box["🟩 Isolated Dev Workspace"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Path & config integrity (`D09`, `L13`)** | Hard blocklist protecting `.agent/`, `.vscode/`, `.cursor/`, `.claude/`, `.git/hooks/`, `.env*`; verify config SHA-256 hashes before every `run_command` | Threat 1 |
| **Canonicalization (`K22`, `L14`)** | Strip Unicode Tags (`U+E0000..U+E007F`), bidi controls (`Trojan Source`), and invisible format characters across `.rules` / repo text + surface visible diff warnings | Threat 2 |
| **Root confinement (`L08`, `K15`)** | Confine file ops inside workspace root using kernel fd-anchored checks (`openat2` with `RESOLVE_BENEATH \| RESOLVE_NO_SYMLINKS` or `realpath()` + `is_relative_to()`), blocking `../` and symlinks to `~/.ssh` | Threat 3 |
| **Sandboxing, OS parity & HITL (`K17`, `D06`)** | Run tests inside **hardened Dev Containers (`no SSH_AUTH_SOCK forwarding`, no Docker socket mount, `no host ~/.aws`)**, or OS-native sandboxes (`Landlock + netns/netfilter` on Linux, `Seatbelt` on macOS, `AppContainer`/`WSL2` on Windows); hardware-back SSH keys (`sk-ed25519`, `F18`) so shell reads yield nothing; show exact argv (`no shell=True`) in UI | Threats 3, 4 |

## Step 6 · Residual risk & trade-offs

- **Container friction & developer ergonomics (`D09`):** Tight host-IDE features (iOS simulators, `testcontainers`) don't run effortlessly inside sealed containers — never solve this by mounting `~/.ssh` or raw `/var/run/docker.sock` (`which grants host root escape`). Instead, fall back to **OS-native `Seatbelt` / `Landlock`, short-lived HTTPS Git credential proxies, rootless Docker-in-Docker / remote test runners, and secret brokering (`K19`)** paired with a `<24h` fast-lane internal mirror SLA (`D14`) so developers never disable controls to hit deadlines.
- **Safe test execution vs poisoned repo tests:** Even if `make test` runs inside a sandbox, cloned repo tests could attack mounted project files or outbound networks — **mount code per branch and block unapproved egress (`K18`)**.
- **Shared responsibility & phased adoption (`D16`, `S00`):** The IDE vendor owns client-side Workspace Trust prompts and approval UX, whereas enterprise **Endpoint/Platform Security** owns **MDM-managed IDE policies** (disabling org-wide `YOLO / autoApprove` flags and restricting `.mcp.json` server allowlists). Roll out **MDM IDE policies + repo `CODEOWNERS` + `K22` CI checks on Day-1** (`workstation UID isolation requires Day-30 tooling`), deploy **pre-built Dev Containers / OS `Seatbelt`/`Landlock` sandboxes + mirror proxy by Day-30**, and enforce hardware-backed SSH/signed commits + enterprise gateway (`S08`) by **Day-90**.

</details>

## Hard edge cases & design trade-offs

1. **Workspace Trust bootstrap (`CVE-2025-59536`, `CVE-2026-21852`):** Never load repo-local `.mcp.json`, `.claude/settings.json`, or override environment variables (`ANTHROPIC_BASE_URL`) *before* the developer confirms explicit workspace trust!
2. **MCP server localhost isolation (`CVE-2025-49596`, `L16`):** Connect local IDE MCP servers via **stdio pipes** or Unix domain sockets (`0600`), never unauthenticated `127.0.0.1` ports vulnerable to browser tabs (`B13`).
3. **One-time command allowlists (`B10`, `MCPoison`):** Approving `pytest` must never approve `sh -c ...` or mutable repo scripts; require exact hash/immutable command matching (`D06`).

## Further reading

- [B05 · Agent edits its own guardrails](../06-breach-anatomies/B05-agent-edits-own-guardrails.md) · [D09 · Securing coding agents & AI in CI](../07-defenses/patterns/D09-securing-coding-agents.md)
- [K17 · Sandboxing agents](../07-defenses/techniques/K17-sandboxing.md) · [K22 · Canonicalization](../07-defenses/techniques/K22-canonicalization.md)
- [Lab L08 · Path traversal & symlink escape](../labs/L08-path-traversal/README.md) · [Lab L13 · Config self-modification](../labs/L13-config-self-modification/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S01 · Design a secure email & calendar assistant](S01-email-assistant.md) · [📚 Part 8](README.md) · [Next: S03 · Design a coding agent that runs in CI ➡](S03-ci-coding-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
