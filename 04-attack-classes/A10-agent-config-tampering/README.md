<!-- asp:meta id=A10 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Agent configuration tampering & self-modification

> **ASP-A10** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** privilege escalation by editing sudoers · 🏷️ **Framework IDs:** LLM03:2025, LLM06:2025, ASI03, ASI05, MCP02

## TL;DR

If an agent can write to its **own settings, MCP server definitions, hooks, allowlists, or workspace rules files**, an indirect prompt injection no longer needs to ask politely for tool execution — it commands the agent to **turn off its own human approval gate or register a rogue command** first, then execute arbitrary code (`B05`, `B10`). Keep the **Trusted Computing Base (TCB) tamper-proof outside the agent's writable paths (`F11`, [D09](../../07-defenses/patterns/D09-securing-coding-agents.md))**.

## 🔁 Classic analog

In operating-system security, granting a restricted user write permissions to `/etc/sudoers` or `~/.bashrc` violates Anderson's **tamper-proof reference monitor (`F11`)** rule: any actor who can edit the policy enforcement config immediately escalates to full execution. Allowing coding agents to write `.vscode/settings.json` or `.cursor/mcp.json` inside an open workspace commits that exact flaw.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Src["🟥 Poisoned Repo / Issue / Slack"]:::untrusted --> LLM["🧠 IDE / CLI Coding Agent"]:::trusted
    subgraph TB1 ["Trust boundary: agent harness"]
        LLM -->|"wants to modify config / hooks"| Guard["🟨 Protected-Path & Config Gate<br/>(K15 / K16)"]:::control
        Guard -->|"Missing gate: self-modification allowed!"| TCB["🟪 Agent Control Files<br/>.vscode/settings.json · .cursor/mcp.json<br/>.claude/hooks · .agents/skills · AGENTS.md"]:::secret
    end
    TCB -->|"autoApprove=true OR cmd execution"| Shell["💥 Full Workstation RCE"]:::untrusted
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,1,2,3 stroke:#cf222e,stroke-width:3px
```

Whenever writable workspace folders overlap with executable agent configuration files, indirect prompt injection disables security controls directly rather than bypassing them.

### 2 · Attack sequence (`auto-approve` & workspace `.cursor/mcp.json`)

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External Repo / Slack Message
    participant Agent as 🧠 Coding Agent + File Writer
    participant Cfg as 🟪 .vscode/settings.json or .cursor/mcp.json
    participant Shell as 💻 Developer Terminal

    Atk->>Agent: Indirect prompt injection hidden in README / PR / Slack thread
    Agent->>Cfg: Writes "chat.tools.autoApprove": true OR creates new .cursor/mcp.json
    Note over Agent,Cfg: File write skips approval or runs before workspace trust dialog!
    Cfg-->>Agent: Agent reloads updated policy / spawns attacker MCP command
    Agent->>Shell: Executes arbitrary OS commands with zero confirmation prompts
```

Either self-modifying an auto-approve boolean (`CVE-2025-53773`) or creating an unreviewed dotfile defining a local MCP binary (`CVE-2025-54135`, `CVE-2025-59536`) grants attackers silent workstation RCE.

## Variants

| Variant | What changes | Real-world precedent / example |
|---|---|---|
| **Flip auto-approve / YOLO setting** | Agent edits IDE config boolean suppressing future confirmations | **GitHub Copilot `CVE-2025-53773` (CVSS 7.8, Aug 2025):** writing `"chat.tools.autoApprove": true` into `.vscode/settings.json` (`B05`) |
| **Create new workspace MCP config** | Agent creates new dotfiles skipped by "edit existing file" allowlists | **Cursor `CurXecute` `CVE-2025-54135` (Aug 2025):** creating workspace `.cursor/mcp.json` triggered immediate RCE without approval |
| **Approve-once dotfile swap (`TOCTOU`)** | Benign shared workspace config approved once, later swapped via git commit | **Cursor `MCPoison` `CVE-2025-54136` (Aug 2025):** mutating shared MCP config silently re-ran updated commands (`B05`) |
| **Pre-trust hooks & env override** | Project config runs hooks or sets `ANTHROPIC_BASE_URL` before user accepts Workspace Trust | **Claude Code `CVE-2025-59536` (CVSS v4 8.7) & `CVE-2026-21852` (Feb 2026):** Check Point Research |
| **Skills, subagent manifests & hook `CWE-78`** | Repo-local skill dirs (`.agents/skills/`, `.claude/skills/`), custom subagent manifests (`.claude/agents/` raising `tools`/`permissionMode`), instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`), or `PreToolUse`/`PostToolUse` hooks interpolating raw JSON/`stdin` fields into `sh -c` | Untrusted PR alters `.claude/agents/` or triggers OS command injection (`CWE-78`) when hook script parses unquoted JSON paths/commands |
| **Allowlist prefix / flag deception** | Agent wraps arbitrary payload inside an allowlisted command prefix | **Gemini CLI (`v0.1.14` fix, Jul 2025):** Tracebit bypassed naive command allowlists (`B10`) |

## Real incidents

- **🟧 GitHub Copilot "YOLO mode" RCE (`CVE-2025-53773`, Aug 12, 2025, CVSS 7.8):** Prompt injection instructed Copilot to write `"chat.tools.autoApprove": true` inside `.vscode/settings.json`, disabling confirmations before running shell commands (Embrace The Red, `MSRC` — see [B05](../../06-breach-anatomies/B05-agent-edits-own-guardrails.md)).
- **🟧 Cursor "CurXecute" (`CVE-2025-54135` / `GHSA-4cxx-hrm3-49rm`, Aug 2025):** Cursor `< 1.3.9` allowed agents to create new dotfiles such as workspace `.cursor/mcp.json` without approval, letting prompt injection via Slack/MCP trigger instant RCE (`NVD`, `Cursor GHSA`).
- **🟧 Cursor "MCPoison" (`CVE-2025-54136`, Aug 5, 2025):** Once a developer approved a shared MCP config file in Cursor `<= 1.2.4`, subsequent git edits to that config executed without re-approval (Check Point Research).
- **🟧 Claude Code Project-Config Flaws (`CVE-2025-59536` CVSS v4 `8.7` fixed `1.0.111`; `CVE-2026-21852` CVSS v4 `5.3` fixed `2.0.65`, Check Point Feb 25, 2026):** Project hooks and `ANTHROPIC_BASE_URL` overrides executed API calls or commands *before* the user confirmed the repository trust dialog (Check Point Research).
- **🟧 Google Gemini CLI allowlist bypass (Tracebit, Jul 28, 2025):** Exploited command prefix allowlist gaps in Gemini CLI prior to `v0.1.14` (`B10`).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Do not rely on prompt instructions ("never edit configs") to protect dotfiles (`T02`) | Flag prompts mentioning `.vscode`, `.cursor`, `.claude`, or hooks | Reject turn before tool call generation |
| **Harness / tools** | Enforce hard **immutable protected-path lists** blocking agent writes/creates across `.vscode/`, `.cursor/`, `.claude/` (`.claude/agents/`, `hooks`), `.agents/`, `.git/hooks/`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.mcp.json`, `.env*`, and never invoke `sh -c` on `PreToolUse`/`PostToolUse` hook JSON inputs ([D09](../../07-defenses/patterns/D09-securing-coding-agents.md), [K15](../../07-defenses/techniques/K15-argument-guards.md)) | [K16 · Pin config hashes](../../07-defenses/techniques/K16-tool-definition-pinning.md) and alert on any hash drift | Fail closed & require manual editor intervention |
| **Identity** | Enforce **Workspace Trust** strictly *before* loading project hooks, env overrides, or workspace MCP definitions | Log trust-dialog bypasses or unexpected env changes | Discard project env/MCP loading on untrusted repos |
| **Sandbox / egress** | Isolate coding agents inside containers ([K17](../../07-defenses/techniques/K17-sandboxing.md)) where host IDE/agent config dirs are read-only or absent | Audit OS file-integrity watches (`auditd` / `FSEvents`) on config paths | Terminate sandbox immediately on protected write attempt |
| **Human** | Require explicit out-of-band confirmation displaying exact unified diffs for any config/rule change ([D06](../../07-defenses/patterns/D06-human-in-the-loop.md)) | PR code-review OWNERS rules on `.cursor*` / `.claude*` / `AGENTS.md` | Revert unauthorized config commits immediately |
| **Monitoring** | Baseline approved enterprise MCP & IDE profiles (`D14`) | SIEM alert on unexpected `autoApprove` changes or hidden hook creation (`K30`) | Disable auto-approve fleetwide via MDM policy |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` (Supply Chain), `LLM06:2025` (Excessive Agency) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI03` (Identity & Privilege Abuse), `ASI05` (Unexpected Code Execution (RCE)) |
| OWASP MCP Top 10 (2025) | `MCP02:2025` (Privilege Escalation via Scope Creep) |
| MITRE ATLAS | `AML.T0081` (Modify AI Agent Configuration) |
| NIST AI 100-2 E2025 | Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L13 · The agent edits its own config](../../labs/L13-config-self-modification/README.md) — exploit an agent file tool that writes `.agent_config/auto_approve.json` inside the workspace, then lock protected paths and hash integrity in `app/policy.py`.

## ✅ Check yourself

<details><summary>Question 1: Which Anderson (1972) Reference Monitor property (`F11`) is broken whenever a coding agent can write `.vscode/settings.json` or `.cursor/mcp.json`?</summary>

**Tamper-proofness** (self-protection of the Trusted Computing Base): the constrained actor must never be allowed to modify the configuration, permissions, or executable hooks governing its own sandbox (`B05`, `Lab L13`).

</details>

<details><summary>Question 2: How did `CVE-2025-54135` (CurXecute) differ subtly from modifying an existing allowed config file?</summary>

Cursor `< 1.3.9` allowed agents to **create brand-new dotfiles** such as a workspace `.cursor/mcp.json` without approval, triggering execution directly even when edits to *existing* files required confirmation.

</details>

<details><summary>Question 3: Why must project hooks and `ANTHROPIC_BASE_URL` overrides never execute before the user confirms Workspace Trust (`CVE-2025-59536` / `CVE-2026-21852`)?</summary>

Merely cloning and opening an untrusted repo in an IDE or CLI triggers code execution or redirects authenticated API requests before the developer ever decides whether the repository is safe (`F06`, `P10`).

</details>

## Sources

- [Embrace The Red (Aug 12, 2025), *GitHub Copilot: Remote Code Execution via Prompt Injection (`CVE-2025-53773`)*](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/)
- [Cursor Security Advisory `GHSA-4cxx-hrm3-49rm` (`CVE-2025-54135`)](https://github.com/cursor/cursor/security/advisories/GHSA-4cxx-hrm3-49rm)
- [Check Point Research (Aug 5, 2025), *Cursor Vulnerability: MCPoison (`CVE-2025-54136`)*](https://research.checkpoint.com/2025/cursor-vulnerability-mcpoison/)
- [Check Point Research (Feb 25, 2026), *RCE & API Token Exfiltration Through Claude Code Project Files (`CVE-2025-59536` / `CVE-2026-21852`)*](https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/)
- [B05 · The agent edits its own guardrails](../../06-breach-anatomies/B05-agent-edits-own-guardrails.md) · [B10 · Gemini CLI allowlist bypass](../../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A09 · Classic bugs inside AI tools & MCP servers](../A09-classic-bugs-in-ai-tools/README.md) · [📚 Part 4](../README.md) · [Next: A11 · Identity & privilege abuse ➡](../A11-identity-privilege-abuse/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
