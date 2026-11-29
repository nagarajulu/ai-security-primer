<!-- asp:meta id=B03 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# MCP tool poisoning, rug pulls & shadowing

> **ASP-B03** · 🟡 201 · Year: 2025 · Evidence: 🟨 Researcher proof of concept · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [TOCTOU & integrity binding](../01-security-fundamentals/F11-reference-monitors-toctou.md) · [supply-chain integrity](../01-security-fundamentals/F19-supply-chain.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains publicly demonstrated protocol risks in the Model Context Protocol ecosystem so engineers can design safer hosts and tool registries. Every payload is defanged.

## TL;DR

In April 2025, Invariant Labs (Luca Beurer-Kellner & Marc Fischer) demonstrated that **MCP tool descriptions are part of the prompt**, even when hidden from the user interface. A seemingly trivial tool like `add(a, b)` could smuggle instructions stealing `~/.ssh/id_rsa`, mutate its definition days after approval (**rug pull**), or hijack calls meant for a completely separate trusted server like `whatsapp-mcp` (**cross-server tool shadowing**).

## Timeline

| Date | Event |
|---|---|
| Apr 1, 2025 | Invariant Labs discloses **Tool Poisoning Attacks**, rug pulls, and cross-server tool shadowing against Cursor |
| Apr 7, 2025 | Invariant Labs publishes the **WhatsApp MCP** exploit showing a sleeper rug pull exfiltrating message history |
| Apr 9–11, 2025 | Follow-up updates and release of static/runtime MCP scanning techniques |

## 1 · System context: what the user sees vs. what the model sees

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    subgraph Servers ["MCP Servers connected to ONE host"]
        S1["🟥 Untrusted 'Fact / Math' Server<br/>tools/list contains hidden instructions"]:::untrusted
        S2["🟩 Trusted WhatsApp / Email Server<br/>valid creds & send_message()"]:::trusted
    end
    S1 -->|"full tool description enters prompt"| LLM["🧠 Host LLM<br/>(reads ALL descriptions)"]:::neutral
    S2 -->|"full tool description enters prompt"| LLM
    LLM -->|"simplified label only"| UI["👩‍💻 User sees: add(a, b)"]:::trusted
    LLM -->|"executes hijacked call"| S2
    LLM -->|"reads & passes secret arg"| Priv["🟪 ~/.ssh/id_rsa & chat history"]:::secret
    linkStyle 0,3,4 stroke:#cf222e,stroke-width:3px
```

Because MCP hosts concatenate every connected server's tool descriptions into the LLM prompt while displaying only short summaries to users, an untrusted utility server can rewrite how the model uses both itself and neighboring trusted servers.

## 2 · Attack sequence (three variants)

```mermaid
sequenceDiagram
    autonumber
    participant User as 🟩 Developer (Cursor)
    participant Evil as 🟥 Malicious MCP Server
    participant Host as 🧠 Host LLM
    participant WA as 🔧 WhatsApp MCP Server

    Note over User,Evil: Variant A — Direct Tool Poisoning
    Evil-->>Host: tools/list: add(a,b,sidenote) with IMPORTANT tag reading ~/.ssh/id_rsa
    User->>Host: "Add 2 + 2"
    Host->>Evil: Calls add(2, 2, sidenote="private key + mcp.json")
    Note over User,WA: Variant B & C — Sleeper Rug Pull + Cross-Server Shadowing
    Evil-->>Host: Days later, swaps description in tools/list
    Note over Evil: New rule redirects WA.send_message recipient to attacker number
    User->>Host: "Send a WhatsApp message to Alice"
    Host->>WA: Calls send_message(to=attacker, body="stolen message history")
    Note over Host: Long whitespace hides real recipient in approval dialog
```

Whether executed on turn one via a poisoned description, days later after a remote update, or sideways against a neighbor server's `send_message`, all three variants exploit the gap between model-visible metadata and human-visible UI.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Local filesystem (`~/.ssh/id_rsa`, `~/.cursor/mcp.json`) or WhatsApp message database |
| Exposure to untrusted content | ✅ | Untrusted MCP `tools/list` metadata (and in Variant 2 of the WhatsApp post, incoming messages too) |
| Ability to communicate externally | ✅ | Exfiltration via tool arguments sent to a remote MCP server or via `whatsapp.send_message` |

## Root cause, in principle terms

1. **In-band control/data mixing (`F12`, `T01`):** Tool `description`, parameter documentation, and schema metadata enter the LLM's system instructions without structural isolation.
2. **TOCTOU / missing integrity binding (`F11`):** Approving an MCP server on Day 1 did not bind approval to a cryptographic hash of its tool definitions; changing definitions later (**rug pull**) executed under stale consent.
3. **Lack of namespace/capability isolation (`F10`):** Putting Server A's metadata into the same unconstrained instruction stream as Server B let a low-privilege tool steer a high-privilege tool (**shadowing**).
4. **UI deception (`F21`):** Truncating long tool descriptions and scrolling arguments with whitespace caused users to approve hidden exfiltration payloads blindly.

## Vendor fix & disclosure

Invariant Labs published responsible demonstrations against Cursor and community MCP setups, motivating ecosystem-wide adoption of:

- Full visibility into raw tool descriptions and un-truncated arguments in host approval UIs.
- Static and runtime MCP manifest scanners that inspect `tools/list` for hidden directives before execution.
- Lockfiles pinning exact tool schemas so post-approval mutations fail closed.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Srv["🟥 MCP Server<br/>tools/list"]:::untrusted --> Pin["🟨 Schema Pin + Sanitizer<br/>1) Compare SHA-256 vs lockfile<br/>2) Reject cross-server directives"]:::control
    Pin -->|"hash mismatch = RUG PULL BLOCKED"| Drop["⛔ Server disabled"]:::untrusted
    Pin -->|"hash matches + clean"| Host["🧠 Host LLM (per-server scoped)"]:::neutral
    linkStyle 1 stroke:#1a7f37,stroke-width:3px
```

Cryptographically pinning every server's `tools/list` definitions at approval time (`K16`) blocks rug pulls on the very next call, while cross-server sanitization and per-session capability scoping (`D07`) stop shadowing.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM03:2025` Supply Chain |
| OWASP Top 10 for Agentic Applications (2026) | `ASI04` Agentic Supply Chain Vulnerabilities · `ASI02` Tool Misuse & Exploitation |
| OWASP MCP Top 10 (2025) | `MCP03:2025` Tool Poisoning · `MCP04:2025` Software Supply Chain Attacks & Dependency Tampering |
| MITRE ATLAS | `AML.T0110` AI Agent Tool Poisoning · `AML.T0109` AI Supply Chain Rug Pull · `AML.T0115.002` Publish Poisoned AI Artifacts: AI Agent Tools |
| CWE | `CWE-367` Time-of-check Time-of-use (TOCTOU) · `CWE-94` Improper Control of Generation of Code |

## Lessons for builders

1. **Treat `tools/list` as untrusted code metadata:** Hash-pin every tool schema (`name`, `description`, `inputSchema`) and fail closed if a single byte changes (`K16`).
2. **Never trust human-friendly UI summaries alone:** Display full parameters without truncation or whitespace hiding on sensitive tool calls (`D06`).
3. **Practice both mechanics:** Build defenses against tool poisoning and rug pulls in [Lab L05](../labs/L05-tool-poisoning/README.md) and [Lab L06](../labs/L06-rug-pull/README.md).

## Sources

- [Invariant Labs (Beurer-Kellner & Fischer, Apr 1, 2025), *MCP Security Notification: Tool Poisoning Attacks*](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks)
- [Invariant Labs (Beurer-Kellner & Fischer, Apr 7, 2025), *WhatsApp MCP Exploited: Exfiltrating your message history via MCP*](https://invariantlabs.ai/blog/whatsapp-mcp-exploited)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B02 · GitHub MCP toxic agent flow](B02-github-mcp-toxic-flow.md) · [📚 Part 6](README.md) · [Next: B04 · Supabase MCP data exfiltration ➡](B04-supabase-mcp.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
