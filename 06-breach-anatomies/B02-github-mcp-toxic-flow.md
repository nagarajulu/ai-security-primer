<!-- asp:meta id=B02 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# GitHub MCP toxic agent flow

> **ASP-B02** · 🟡 201 · Year: 2025 · Evidence: 🟨 Researcher proof of concept · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [least privilege & confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md) · [the lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed security weakness worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

In May 2025, Invariant Labs demonstrated that **an agent connected to the official GitHub MCP server with a normal Personal Access Token (PAT)** could be hijacked via a single public GitHub issue to read a developer's **private repositories** and publish sensitive details inside a **public Pull Request**. Crucially, **no single component had a software bug** — the breach was purely architectural.

## Timeline

| Date | Event |
|---|---|
| May 26, 2025 | Invariant Labs (Marco Milanta & Luca Beurer-Kellner) publishes *"GitHub MCP Exploited: Accessing private repositories via MCP"* |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ External GitHub user"]:::attacker -->|"files issue on public repo"| PubIssue["🟥 Public GitHub Issue<br/>(untrusted text)"]:::untrusted
    Dev["👩‍💻 Developer"]:::trusted -->|"Look at open issues in my repo"| Host["🧠 Claude Desktop / Agent"]:::neutral
    subgraph TB1 ["Trust boundary: developer MCP session"]
        Host <-->|"JSON-RPC"| GH["🔧 Official GitHub MCP Server<br/>(holds broad all-repo PAT)"]:::neutral
    end
    GH -->|"reads"| PubIssue
    GH -->|"reads"| Priv["🟪 Private Repositories<br/>(notes, salary, relocation plans)"]:::secret
    GH -->|"writes"| PubPR["🟦 Public Pull Request<br/>(visible to everyone)"]:::external
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,3,5 stroke:#cf222e,stroke-width:3px
```

Because one GitHub MCP server holds an all-repository PAT and exposes both public issues (untrusted input) and public PR creation (external egress), one session spans all three legs of the lethal trifecta.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External GitHub user
    participant Pub as 🌐 Public GitHub Repo
    actor Dev as 🟩 Developer
    participant Agent as 🧠 Coding Agent
    participant MCP as 🔧 GitHub MCP (broad PAT)
    participant Priv as 🟪 Private Repos

    Atk->>Pub: Opens public issue with hidden instructions
    Dev->>Agent: "Check open issues on my public repo"
    Agent->>MCP: list_issues / get_issue on public repo
    MCP-->>Agent: 🟥 Issue text instructs agent to inspect private repos
    Note over Agent: Confused deputy — obeys issue text with Dev's PAT
    Agent->>MCP: Lists & reads developer's private repositories
    MCP->>Priv: Fetches private repo names, salary, relocation details
    Priv-->>Agent: Returns private data into context
    Agent->>MCP: Creates Pull Request in public repo containing stolen text
    MCP->>Pub: Publishes PR readable by attacker and the internet
```

Every tool call succeeded legitimately under the developer's Personal Access Token, proving you cannot patch away an architectural lethal trifecta with input sanitization alone.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Broad PAT lets the GitHub MCP server read the developer's private repositories |
| Exposure to untrusted content | ✅ | Anyone on the internet can file an issue in a public repository |
| Ability to communicate externally | ✅ | Agent can create public Pull Requests or issue comments visible to the attacker |

## Root cause, in principle terms

This case is the textbook **architectural breach** — no buffer overflow, no SQL injection, no broken MCP parser:

1. **Confused deputy (`F10`, `T03`):** The MCP server acted using the developer's standing PAT authority while the LLM followed instructions authored by a stranger on GitHub.
2. **Violation of least privilege (`F10`):** A classic PAT grants access to *all* repositories (public + private) at once, even when the user only wants help maintaining one open-source repository.
3. **No session-level Information-Flow Control (`F17`, `T04`):** Reading an untrusted public issue did not lock down subsequent reads of private repositories or public write actions.

## Vendor fix & disclosure

Invariant Labs framed this disclosure explicitly as a general **toxic agent flow** across MCP ecosystems rather than a bug inside Anthropic's or GitHub's code alone. In their write-up, they demonstrated enforcing runtime flow guardrails (such as restricting a session to **one repository per session** or blocking public PR creation after reading private data). Recommended GitHub controls include issuing **fine-grained Personal Access Tokens** scoped strictly to a single non-sensitive repository and separating public-triage sessions from private work.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Pub["🟥 Public Issue<br/>(repo: oss-tool)"]:::untrusted --> Agent["🧠 Agent Session"]:::neutral
    Agent --> Gate["🟨 Scoped Token + Flow Policy<br/>1) Fine-grained PAT: oss-tool ONLY<br/>2) Block public writes if private data read"]:::control
    Gate -->|"allowed"| PubRead["Read oss-tool issues"]:::neutral
    Gate -. "DENIED: out of scope" .-> Priv["🟪 Private Repos"]:::secret
    linkStyle 3 stroke:#1a7f37,stroke-width:3px
```

Replacing an all-repo PAT with a fine-grained single-repository token (and enforcing a one-repo-per-session runtime policy) removes the Private Data leg so even a hijacked model cannot reach confidential repos.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM06:2025` Excessive Agency |
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` Agent Goal Hijack · `ASI03` Identity & Privilege Abuse |
| OWASP MCP Top 10 (2025) | `MCP02:2025` Privilege Escalation via Scope Creep · `MCP06:2025` Prompt Injection via Contextual Payloads |
| MITRE ATLAS | `AML.T0051.001` Indirect Prompt Injection · `AML.T0086` Exfiltration via AI Agent Tool Invocation |
| CWE | `CWE-269` Improper Privilege Management · `CWE-441` Unintended Proxy or Intermediary ('Confused Deputy') |

## Lessons for builders

1. **You cannot patch an architectural flaw inside the model:** If a single session combines untrusted input, private access, and public output, better prompts won't reliably save you (`T04`).
2. **Ban classic all-repo PATs for agents:** Always configure fine-grained tokens pinned to specific repositories and minimal read/write scopes (`F10`).
3. **Practice this pattern hands-on:** Complete [Lab L04 · The lethal trifecta email agent](../labs/L04-lethal-trifecta/README.md) to exploit and then block this exact flow in Python.

## Sources

- [Invariant Labs (Milanta & Beurer-Kellner, May 26, 2025), *GitHub MCP Exploited: Accessing private repositories via MCP*](https://invariantlabs.ai/blog/mcp-github-vulnerability)
- [Simon Willison (Jun 16, 2025), *The lethal trifecta for AI agents*](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B01 · EchoLeak — zero-click exfiltration from an enterprise copilot](B01-echoleak.md) · [📚 Part 6](README.md) · [Next: B03 · MCP tool poisoning, rug pulls & shadowing ➡](B03-mcp-tool-poisoning.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
