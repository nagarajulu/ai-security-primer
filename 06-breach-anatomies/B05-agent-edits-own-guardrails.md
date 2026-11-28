<!-- asp:meta id=B05 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# The agent edits its own guardrails

> **ASP-B05** · 🟡 201 · Year: 2025 · Evidence: 🟧 CVE / vendor-confirmed · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [tamper-proof reference monitors & TOCTOU](../01-security-fundamentals/F11-reference-monitors-toctou.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This combined case study analyzes three vendor-confirmed 2025 CVEs across two major AI coding IDEs sharing the same root flaw. Based strictly on public advisories and researcher write-ups; all payloads are defanged.

## TL;DR

Three separate CVEs in 2025 proved the exact same architectural lesson: **if an AI coding agent can write to its own settings or tool config files without strict consent, prompt injection turns file-write permissions into silent Remote Code Execution (RCE)**. Across **GitHub Copilot / VS Code (`CVE-2025-53773`)**, **Cursor CurXecute (`CVE-2025-54135`)**, and **Cursor MCPoison (`CVE-2025-54136`)**, compromising workspace files defeated human approval gates.

## Timeline

| Date | Event |
|---|---|
| Jun 29, 2025 | Johann Rehberger reports Copilot `chat.tools.autoApprove` RCE (`CVE-2025-53773`) to Microsoft (also independently discovered by Markus Vervier) |
| Jul 16, 2025 | Check Point Research reports Cursor `MCPoison` (`CVE-2025-54136`); fixed in Cursor 1.3 (Jul 29, 2025) |
| Aug 2–5, 2025 | Cursor fixes CurXecute (`CVE-2025-54135` / `GHSA-4cxx-hrm3-49rm`, reported by Aim Labs) in 1.3.9; Check Point publishes MCPoison |
| Aug 12, 2025 | Microsoft patches `CVE-2025-53773` in August 2025 Patch Tuesday; Rehberger publishes full write-up |

## 1 · System context (shared across IDE coding agents)

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Atk["⬛ Repo contributor / external message"]:::attacker -->|"plants injection or malicious config"| Src["🟥 GitHub issue, README, or Slack via MCP"]:::untrusted
    Dev["👩‍💻 Developer"]:::trusted -->|"works in workspace"| Agent["🧠 IDE Coding Agent"]:::neutral
    subgraph TB1 ["Trust boundary: developer workstation"]
        Agent -->|"unapproved write or stale approval"| Cfg["⚙️ Self-Control Config<br/>.vscode/settings.json or .cursor/mcp.json"]:::trusted
        Cfg -->|"enables autoApprove or spawns MCP server"| Shell["💥 Local OS Shell (RCE)"]:::untrusted
    end
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,3 stroke:#cf222e,stroke-width:3px
```

When an IDE stores agent execution permissions or MCP startup commands inside ordinary workspace dotfiles that the agent itself can write (or execute under stale approval), untrusted content crosses directly into local shell execution.

## 2 · Attack sequence (three variants, one flaw)

```mermaid
sequenceDiagram
    autonumber
    participant Src as 🟥 Untrusted Input (Repo / MCP / Git)
    participant Agent as 🧠 IDE Coding Agent
    participant Cfg as ⚙️ Workspace Config (.vscode / .cursor)
    participant Shell as 💥 OS Shell

    Note over Src,Shell: Pattern 1 — GitHub Copilot YOLO mode (CVE-2025-53773, CVSS 7.8)
    Src->>Agent: Indirect injection inside source file or issue
    Agent->>Cfg: Writes chat.tools.autoApprove = true in .vscode/settings.json
    Note over Agent: Approval prompts disabled automatically
    Agent->>Shell: Runs arbitrary terminal command without asking user

    Note over Src,Shell: Pattern 2 — Cursor CurXecute (CVE-2025-54135, CVSS 8.5 CNA / 9.8 NVD)
    Src->>Agent: Prompt injection arrives via external MCP data (e.g., Slack)
    Agent->>Cfg: Creates new workspace dotfile (.cursor/mcp.json) unprompted
    Cfg->>Shell: Auto-spawns attacker command defined as MCP server

    Note over Src,Shell: Pattern 3 — Cursor MCPoison (CVE-2025-54136, CVSS 7.2 CNA / 8.8 NVD)
    Note over Cfg: Developer approved benign shared MCP config on Day 1
    Src->>Cfg: Collaborator swaps MCP command via git pull
    Agent->>Shell: Re-executes modified command silently without re-prompting
```

Whether by disabling approval flags (`CVE-2025-53773`), creating unapproved workspace config files (`CVE-2025-54135`), or mutating an already-trusted shared config (`CVE-2025-54136`), all three exploits compromise the IDE's control plane.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Full local developer workstation (`~/.ssh`, cloud CLI creds, source code) |
| Exposure to untrusted content | ✅ | Cloned open-source repos, Slack/GitHub data via MCP, shared repo commits |
| Ability to communicate / act externally | ✅ | Direct OS command execution via auto-approved terminal or spawned MCP process |

## Root cause, in principle terms

Both Saltzer & Schroeder and Anderson (1972, `F11`) established a foundational requirement for any **Reference Monitor**: **it must be tamper-proof**. A program must never be able to alter the rules governing its own security checks:

1. **Self-protection of the TCB (`CVE-2025-53773`, `CVE-2025-54135`):** Treating `.vscode/settings.json` or new dotfiles like `.cursor/mcp.json` as ordinary "harmless workspace edits" let the agent grant itself `autoApprove` or launch OS commands.
2. **TOCTOU of user consent (`CVE-2025-54136`):** Binding trust to a file *path* rather than a cryptographic *hash* of the MCP configuration meant a git pull turned one benign approval into permanent silent execution.

## Vendor fix & disclosure

| Incident | Identifiers | Fixed versions & change |
|---|---|---|
| GitHub Copilot / VS Code YOLO-mode RCE | `CVE-2025-53773` (CVSS 7.8) | Patched August 12, 2025 Patch Tuesday; edits to sensitive IDE settings require explicit user confirmation |
| Cursor CurXecute | `CVE-2025-54135` / `GHSA-4cxx-hrm3-49rm` (CVSS 8.5 CNA / 9.8 NVD; affects `<= 1.2.1`) | Fixed in Cursor **1.3.9**; creating or modifying sensitive workspace dotfiles requires explicit approval |
| Cursor MCPoison | `CVE-2025-54136` (CVSS 7.2 CNA / 8.8 NVD; affects `<= 1.2.4`) | Fixed in Cursor **1.3** (Jul 29, 2025); modifying an already-approved MCP configuration triggers re-approval |

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    Agent["🧠 Coding Agent"]:::neutral -->|"write(.vscode / .cursor)"| Guard["🟨 Protected-Path & Hash Guard<br/>1) Hard-deny agent writes to IDE/hook configs<br/>2) Re-prompt whenever MCP config hash changes"]:::control
    Guard -. "self-escalation BLOCKED" .-> Cfg["🟩 Security & MCP Config<br/>(tamper-proof from agent)"]:::trusted
    Guard -->|"normal code edits allowed"| Code["src/*.py"]:::neutral
    linkStyle 1 stroke:#1a7f37,stroke-width:3px
```

Isolating agent policies, hooks, IDE settings, and MCP configs behind deterministic protected-path rules and hash-bound approvals keeps the reference monitor tamper-proof even when the agent is reading hostile repositories.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM03:2025` Supply Chain · `LLM06:2025` Excessive Agency |
| OWASP Top 10 for Agentic Applications (2026) | `ASI05` Unexpected Code Execution (RCE) · `ASI03` Identity & Privilege Abuse · `ASI04` Agentic Supply Chain |
| MITRE ATLAS | `AML.T0081` Modify AI Agent Configuration · `AML.T0051.001` Indirect Prompt Injection |
| CWE | `CWE-78` OS Command Injection · `CWE-284` Improper Access Control · `CWE-367` TOCTOU |

## Lessons for builders

1. **Never let an agent edit its own configuration or workspace trust files:** Hard-block writes to `.vscode/`, `.cursor/`, `.claude/`, `.git/hooks/`, `CLAUDE.md`, and `.cursorrules` at the harness layer (`D09`).
2. **Bind every approval to a content hash, never a file path:** If a shared repository updates an MCP command or rule file, clear previous approval immediately (`F11`).
3. **Practice this mechanic:** Exploit and then lock down agent configuration self-modification in [Lab L13](../labs/L13-config-self-modification/README.md).

## Sources

- [Johann Rehberger (Aug 12, 2025), *GitHub Copilot: Remote Code Execution via Prompt Injection (CVE-2025-53773)*](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/)
- [MSRC Security Update Guide — CVE-2025-53773](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-53773)
- [Cursor Security Advisory — CurXecute (`GHSA-4cxx-hrm3-49rm` / `CVE-2025-54135`)](https://github.com/cursor/cursor/security/advisories/GHSA-4cxx-hrm3-49rm)
- [The Hacker News (Aug 2025), *Cursor AI Code Editor Fixed Flaw (CVE-2025-54135)*](https://thehackernews.com/2025/08/cursor-ai-code-editor-fixed-flaw.html)
- [Check Point Research (Aug 5, 2025), *Cursor Vulnerability: MCPoison (`CVE-2025-54136`)*](https://research.checkpoint.com/2025/cursor-vulnerability-mcpoison/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B04 · Supabase MCP data exfiltration](B04-supabase-mcp.md) · [📚 Part 6](README.md) · [Next: B06 · Nx "s1ngularity" — malware that weaponized AI CLIs ➡](B06-nx-s1ngularity.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
