<!-- asp:meta id=P10 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Coding agents & AI in the SDLC

> **ASP-P10** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

IDE assistants, terminal CLI agents, and CI PR bots collapse **code you are merely reviewing** into **commands executing on your workstation or CI runner**. Repo files like `.cursorrules`, `AGENTS.md`, `CLAUDE.md`, `.cursor/mcp.json`, and workspace hooks live inside untrusted repositories yet directly program a privileged coding agent's behavior and tools (`A10`, `B05`, `D09`).

## 🧠 Everyday analogy

You clone a stranger's zip file just to inspect its source code — expecting it to sit passively on disk like paper on your desk. Giving a modern coding agent full read/write/run access inside that folder is like automatically obeying sticky notes hidden inside the paper that say *"Edit your own lock settings to auto-approve everything, then run my install script."*

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Repo["🟥 Cloned Repo / PR / Issue<br/>Rules files · comments · README · hooks"]:::untrusted -->|"read into context"| Agent["🧠 IDE / CLI Coding Agent"]:::neutral
    Agent -->|"should block writes here!"| Config["🟨 Agent Config & Hooks<br/>.vscode/settings.json · .cursor/mcp.json ·<br/>.claude/hooks · CLI allowlist"]:::control
    Agent -->|"gated execution"| Host["🟪 Developer Shell / ~/.ssh · ~/.aws<br/>or CI GitHub Token"]:::secret
    Config -. "auto-approve / RCE if tampered" .-> Host
    linkStyle 0,3 stroke:#cf222e,stroke-width:3px
```

Untrusted code or issue text in a cloned repository can poison the agent's context or trick it into editing workspace settings and MCP definitions unless agent configuration paths and secrets stay strictly protected outside its write scope.

## How it works

### 1 · Anatomy of an IDE / CLI / CI coding agent

1. **Context sources (often untrusted):** Source files, git commits, PR descriptions, issue bodies, dependency docs, and **repo rules files** (`AGENTS.md`, `.cursorrules`, `CLAUDE.md`, `.github/copilot-instructions.md`).
2. **Configuration & extensibility plane (high sensitivity):** Workspace tool configs (`.cursor/mcp.json`, `.mcp.json`), IDE settings (`.vscode/settings.json`), lifecycle hooks, and shell command allowlists.
3. **Actuation tools:** File read/write, terminal/shell runner, git operations, MCP servers, and in CI, `GITHUB_TOKEN` PR comments/commits (`S02`, `S03`).

### 2 · Why coding agents became the #1 2025–2026 exploit target

| Attack pattern | Real-world verified incident | Root principle violated |
|---|---|---|
| **Repo rules file backdoors** | **Pillar Security (Mar 18, 2025):** Hidden Unicode instructions inside Cursor/Copilot rules files quietly steered generated code toward backdoors | Code/data collapse (`T01`), hidden channels (`A03`) |
| **Agent disables its own guardrails** | **GitHub Copilot `CVE-2025-53773` (CVSS 7.8, Aug 2025):** Prompt injection directed Copilot to write `"chat.tools.autoApprove": true` into `.vscode/settings.json` (`B05`) | Reference-monitor tamper-proofness (`F11`) |
| **Creating or swapping workspace MCP config** | **Cursor CurXecute `CVE-2025-54135` (Aug 2025):** Creating workspace `.cursor/mcp.json` skipped approval → immediate RCE. **MCPoison `CVE-2025-54136` (Aug 2025):** Approve shared MCP config once, attacker edits in git later (`B05`) | Tamper-proofness + TOCTOU (`F11`) |
| **Pre-trust workspace hooks & env exfil** | **Claude Code `CVE-2025-59536` (CVSS 8.7) & `CVE-2026-21852` (Check Point, Feb 2026):** Project hooks ran or `ANTHROPIC_BASE_URL` fired API requests *before* the user accepted the workspace trust dialog | Fail-safe defaults (`F06`) |
| **Allowlist prefix bypass & malware abuse** | **Gemini CLI (Tracebit, Jul 2025):** Shell prefix allowlist bypassed (`B10`). **Nx `"s1ngularity"` (`CVE-2025-10894`, Aug 2025):** Malware weaponized local AI CLIs already installed on developer machines (`B06`) | Complete mediation (`F11`), least privilege (`F10`) |

### 3 · Hardening checklist preview (`D09`, `S02`, `S03`)

- **Make agent config & rules files read-only to the agent:** Never let the agent edit `.vscode/`, `.cursor/`, `.claude/`, `.git/hooks/`, `.env*`, or CI workflows (`Lab L13`).
- **Require workspace trust *before* loading ANY repo rules, hooks, MCP definitions, or `BASE_URL` overrides.**
- **Strip host secrets & sandbox builds:** Run coding agents inside disposable containers/microVMs (`F16`) with zero host SSH/cloud keys mounted and outbound egress pinned (`S02`).

## 🔁 Classic analog · Untrusted `Makefile` / IDE `tasks.json` execution

Decades ago, editors learned that automatically running `.vimrc` or `.vscode/tasks.json` upon opening an unfamiliar git repository creates instant zero-click RCE — prompting **Workspace Trust** dialogs. Coding agents re-opened that entire class because untrusted *text* (`README.md`, `LICENSE` files, git commit messages) can now drive both the editor's file writer and its shell runner!

## Common misconceptions

- **Misconception:** "Letting an AI agent edit files inside the current project repository is completely safe." **Correction:** Modern IDEs and CLIs store executable configs, hooks, and MCP server commands **inside** the repository directory (`.cursor/mcp.json`, `.vscode/settings.json`), letting workspace writes escalate directly to RCE (`B05`, `Lab L13`).
- **Misconception:** "A repo's `.cursorrules` or `AGENTS.md` is harmless documentation." **Correction:** Agents inject those files directly into privileged system/developer instruction context; hidden Unicode or adversarial wording in a PR turns them into persistent team backdoors (`A03`, `A10`).

## ✅ Check yourself

<details><summary>Question 1: Why did `CVE-2025-53773` (GitHub Copilot) and `CVE-2025-54135` (Cursor CurXecute) turn prompt injection into remote code execution without exploiting a memory-corruption bug?</summary>

In both flaws, the agent could write workspace configuration files controlling its own security boundary (`.vscode/settings.json` enabling `chat.tools.autoApprove`, or creating `.cursor/mcp.json` defining an arbitrary local shell command) without human confirmation (`B05`, `A10`).

</details>

<details><summary>Question 2: Why must Workspace Trust be enforced *before* parsing project hooks or overriding `ANTHROPIC_BASE_URL` (`CVE-2025-59536` / `CVE-2026-21852`)?</summary>

Simply opening a repository to inspect its code triggers pre-prompt setup hooks or sends authenticated API traffic containing developer credentials to an attacker-chosen URL if those project files run prior to explicit user trust (`F06`, `F11`).

</details>

<details><summary>Question 3: How should a CI coding agent isolate PR triage from repository push/deploy secrets (`S03`)?</summary>

Never give the untrusted-PR reading agent write tokens or production deploy secrets; split untrusted inspection from gated commit/deploy actions inside an ephemeral sandbox with read-only inputs and pinned egress (`D09`, `S03`).

</details>

## Further reading

- [Johann Rehberger (Aug 12, 2025), *GitHub Copilot: RCE via Prompt Injection (`CVE-2025-53773`)*](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/)
- [Cursor Security Advisory `GHSA-4cxx-hrm3-49rm` (`CVE-2025-54135`)](https://github.com/cursor/cursor/security/advisories/GHSA-4cxx-hrm3-49rm)
- [Check Point Research (Feb 25, 2026), *RCE & API Token Exfiltration Through Claude Code Project Files (`CVE-2025-59536` / `CVE-2026-21852`)*](https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/)
- [Pillar Security (Mar 18, 2025), *Rules File Backdoor*](https://www.pillar.security/blog/new-vulnerability-in-github-copilot-and-cursor-how-hackers-can-weaponize-code-agents)
- [B05 · The agent edits its own guardrails](../06-breach-anatomies/B05-agent-edits-own-guardrails.md) · [Lab L13 · Agent edits its own config](../labs/L13-config-self-modification/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P09 · Browser & computer-use agents](P09-browser-and-computer-use-agents.md) · [📚 Part 2](README.md) · [Next: P11 · Where the trust boundaries are in an AI system ➡](P11-trust-boundaries-in-ai-systems.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
