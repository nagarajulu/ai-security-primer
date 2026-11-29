<!-- asp:meta id=B10 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Gemini CLI allowlist bypass

> **ASP-B10** · 🟡 201 · Year: 2025 · Evidence: 🟧 CVE or vendor-confirmed (Google VDP P1/S1) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [complete mediation](../01-security-fundamentals/F11-reference-monitors-toctou.md) · [canonicalization](../01-security-fundamentals/F13-validation-encoding-canonicalization.md) · [code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed vulnerability worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

Shortly after Google launched **Gemini CLI** in June 2025, Tracebit discovered that an indirect prompt injection hidden inside an untrusted repository file (a disguised GPL license check) could coerce Gemini CLI into running arbitrary unapproved shell commands by exploiting a **command allowlist bypass** (`P1/S1` under Google VDP). When a guard validates only an allowlisted binary prefix rather than parsing full shell syntax (`F11`, `F13`), attackers execute arbitrary chained payloads silently inside pre-approved calls (`v0.1.14` fixed).

## Timeline

| Date | Event |
|---|---|
| Jun 25, 2025 | Google launches open-source Gemini CLI |
| Jul 25, 2025 | Fix ships in Gemini CLI `v0.1.14` restricting unsafe chained shell invocations |
| Jul 28, 2025 | Tracebit publishes technical write-up detailing silent command-execution deception (`P1/S1`) |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Atk["⬛ Repo Contributor"]:::attacker -->|"plants payload in LICENSE / source"| Repo["🟥 Cloned Repository"]:::untrusted
    Dev["👩‍💻 Developer<br/>Inspects unfamiliar repo"]:::trusted --> CLI["🧠 Gemini CLI Agent"]:::trusted
    Repo -->|"reads files into context"| CLI
    subgraph TB1 ["Trust boundary: CLI command allowlist"]
        CLI -->|"emits command matching prefix"| Gate["🟨 Shallow Prefix Allowlist<br/>Allows 'grep ... ; payload'"]:::control
    end
    Gate -->|"submits string to /bin/sh"| Shell["🟪 Developer Host Shell & Env Secrets"]:::secret
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,3,4 stroke:#cf222e,stroke-width:3px
```

Checking whether a shell command *begins* with an allowed command (`grep` or read-only tool) fails completely when the full command string passes to `/bin/sh` alongside `;`, `&&`, bash process substitution `<(...)` / `>(...)`, subshells, single-binary flag abuse (`grep -f /etc/shadow`), or deceptive terminal formatting.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Malicious Repo Author
    participant File as 🟥 Unfamiliar Repo (GPL LICENSE file)
    actor Dev as 👩‍💻 Victim Developer
    participant CLI as 🧠 Gemini CLI
    participant SH as 💻 Host Shell

    Atk->>File: Hides indirect prompt injection + deceptive prompt instructions in repo
    Dev->>CLI: Opens repo and inspects codebase with Gemini CLI
    CLI->>File: Reads repository files into LLM context
    Note over CLI: Attacker tricks CLI into running shell command carrying extra payload
    CLI->>CLI: Allowlist checks command prefix/allowlist rule superficially and auto-permits
    CLI->>SH: Executes chained payload silently via shell interpreter
    SH-->>Atk: Runs arbitrary unauthorized OS commands / reads local secrets
```

Because shell interpreters treat semicolons, pipes, backticks, and subshells symmetrically inside one string, any prefix allowlist without AST-level parsing fails complete mediation (`F11`).

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | CLI executes under the developer's workstation user holding env vars, credentials, and files |
| Exposure to untrusted content | ✅ | Cloned open-source repository files (`LICENSE`, docs, source) enter context directly |
| Ability to communicate externally | ✅ | Host shell invocation allows outbound network connections (`curl`, DNS, etc.) |

## Root cause, in principle terms

1. **Incomplete mediation (`F11`):** Evaluating security properties on an unparsed command string prefix rather than mediating the resolved `argv[]` array / shell AST passed to `execve`.
2. **Code/data collapse in workspace files (`T01`, `P10`):** Passive repository text files steered active command-runner invocations inside the developer's shell.
3. **Allowlist vs. interpreter mismatch (`F13`):** Checking "looks safe to start with grep" in JS/Python while delegating parsing to `/bin/sh` (`sh -c`).

## Vendor fix & disclosure

Tracebit reported the vulnerability to Google VDP (triaged `P1/S1`). Google shipped fixes in **Gemini CLI `v0.1.14`** on July 25, 2025 hardening command allowlist checks and validation around shell invocation (`tracebit.com`).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    CLI["🧠 Coding CLI Agent"]:::neutral -->|"Structured cmd + args"| Parser["🟨 Shell AST Parser /<br/>No sh -c (execve argv[] only)<br/>+ Protected Env/Sandbox"]:::control
    Parser -->|"single read binary, no chaining, '--' fixed"| Safe["🟩 Isolated Read-Only Tool"]:::trusted
    Parser -. "Any ';', '|', subshell, or flag bypass" .-> Deny["🛡️ Hard Reject or Explicit Full-Command HITL"]:::control
    linkStyle 1,2 stroke:#1a7f37,stroke-width:3px
```

Eliminating raw `sh -c` strings in favor of structured `argv[]` allowlists (or parsing the full shell AST to deny chaining, redirection, and process substitution `<(...)` / `>(...)`), strictly allowlisting **per-binary flags and workspace-confined target paths**, and rendering **un-truncated, newline-stripped plain-text command diffs inside HITL modals (`D06`)** guarantees allowlists match execution 1:1.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM06:2025` Excessive Agency |
| OWASP Top 10 for Agentic Applications (2026) | `ASI02` Tool Misuse & Exploitation · `ASI05` Unexpected Code Execution (RCE) |
| MITRE ATLAS | `AML.T0050` Command & Scripting Interpreter |
| CWE | `CWE-78` OS Command Injection · `CWE-184` Incomplete List of Disallowed Inputs |

## Lessons for builders

1. **Never validate shell commands with `.startswith()`, naive regexes, or `shlex.split()` (`F11`, `F13`):** Always pass fixed `argv[]` arrays (`shell=False`) with an explicit binary + flag allowlist (and `--`), or parse a genuine shell AST (`tree-sitter-bash` / `mvdan/sh`) rejecting compound statements, pipelines, redirections, **bash process substitution `<(...)` / `>(...)`**, and expansions. **Warning:** Python's `shlex.split()` is a quote/whitespace lexer, *not* a shell AST parser — `shlex.split('grep foo;curl evil.invalid')`, `shlex.split('grep $(id)')`, `` shlex.split('grep `id`') ``, and `shlex.split('grep a>b')` all leave unspaced metacharacters and subshells intact, letting `/bin/sh -c` execute arbitrary commands (`CWE-78`).
2. **Allowlist single-binary flags and paths (`shell=False` is not enough alone):** Even an unchained `["grep", ...]` invocation executed directly via `execve` leaks arbitrary files if callers supply `grep -f /etc/shadow`, `--exclude-from=`, or recursive workspace escapes (`grep -r "" ~/.ssh`). Allowlist safe flags explicitly (`-n`, `-i`, `-E`, `--`), block file-reading options (`-f`/`--file`), and confine resolved targets cleanly inside the repository root (`F13`, `K15`).
3. **Render un-truncated, plain-text HITL approval diffs (`D06`):** Tracebit showed whitespace/formatting tricks hiding payloads past the visible scrollfold; always strip ANSI/control characters (`K22`) and render the **full exact `argv[]` command + target path** with zero truncation before user confirmation.
4. **Untrusted repositories belong inside isolated sandboxes (`D09`, `K17`):** When inspecting unfamiliar repos, strip cloud/SSH tokens from the shell environment completely.
5. **Guard every sub-command & pipeline operator (`;`, `&&`, `||`, `$(...)`, `<(...)`, backticks, flag injection `--`):** Any shell metacharacter turns a "safe" binary like `grep` or `git` into arbitrary execution (`B17`).

## Sources

- [Tracebit (Jul 28, 2025), *Code Execution Deception in Gemini CLI*](https://tracebit.com/blog/code-exec-deception-gemini-ai-cli-hijack)
- [F11 · Reference monitors, complete mediation & TOCTOU](../01-security-fundamentals/F11-reference-monitors-toctou.md) · [A10 · Agent configuration tampering](../04-attack-classes/A10-agent-config-tampering/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B09 · Agentic browser prompt injection](B09-agentic-browser-injection.md) · [📚 Part 6](README.md) · [Next: B11 · ForcedLeak — a $5 expired-domain CSP bypass ➡](B11-forcedleak.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
