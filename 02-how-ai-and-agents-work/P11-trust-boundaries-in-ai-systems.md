<!-- asp:meta id=P11 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Where the trust boundaries are in an AI system

> **ASP-P11** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

An AI agent looks like one smart chat box, yet data crosses at least **five distinct trust boundaries** on every request. Drawing the **canonical agent Data-Flow Diagram (DFD)** makes every boundary explicit so you stop treating the model itself as a wall and place real controls where trust actually changes.

## 🧠 Everyday analogy

A restaurant looks simple from a booth, yet it enforces clear zones: the street (anyone can drop flyers), the dining room (customers), the kitchen (staff and knives), and the back safe (cash and keys). Mixing the street flyer straight onto the chef's order spike without checking who wrote it is how an agent gets tricked.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    User["👩‍💻 Authenticated user"]:::trusted
    Atk["⬛ External author / attacker"]:::attacker
    Ext["🌐 Web, emails, issues, PRs"]:::untrusted

    subgraph TB1 ["Trust boundary: agent harness"]
        LLM["🧠 LLM context window"]:::neutral
        Gate["🛡️ Policy & auth gate"]:::control
        Mem["🧠 RAG / long-term memory"]:::secret
    end

    Priv["🗄️ Private files, DB, secrets"]:::secret
    Cfg["⚙️ Rules, MCP config, hooks"]:::trusted
    Sink["📤 Network, email, shell, UI"]:::external

    User -->|"prompt"| LLM
    Atk -->|"plants content"| Ext
    Ext -->|"retrieved / fetched text"| LLM
    LLM <-->|"read / write"| Mem
    LLM -->|"proposed tool call"| Gate
    Gate -->|"read / query"| Priv
    Gate -->|"must protect"| Cfg
    Gate -->|"egress / render"| Sink
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

This canonical agent DFD is reused across the primer: every external source is untrusted red, confidential data is purple, config files are high-integrity green, and every call from the LLM passes through an amber gate outside the model.

## How it works

### The five trust boundaries in any tool-using agent

| Boundary | What crosses it | Typical mistake | Required control |
|---|---|---|---|
| **1 · External content → Context** | Web pages, inbound email, GitHub issues, uploaded PDFs, tool error messages | Treating retrieved text as equivalent to user intent | Track provenance/taint (`K13`); separate data from planning (`D02`) |
| **2 · Third-party tool metadata → Context** | MCP `tools/list`, plugin descriptions, workspace `.cursorrules`/`CLAUDE.md` | Injecting remote or repo-controlled descriptions unverified | Hash-pin schemas (`K16`), inspect rules files as code (`A10`) |
| **3 · LLM → Tool execution** | Model emits `tool_call` JSON arguments | Executing whatever the model asks or checking only command prefixes | Deterministic policy gate (`K14`), strict arg/path/SQL guards (`K15`), scoped OAuth (`K20`) |
| **4 · Context → Persistent state / Config** | Writes to long-term memory, RAG corpus, `.vscode/settings.json`, `.cursor/mcp.json` | Letting an untrusted session modify future sessions or its own guardrails | Write-gate memory (`D08`); protect agent config paths (`B05`) |
| **5 · Context / Tools → External sinks & UI** | HTTP requests, emails, Slack posts, rendered Markdown images/links | Auto-rendering Markdown images (`B01`) or sending raw secrets to external hosts | Strip/proxy output rendering (`K21`), egress allowlists (`K18`), break the trifecta (`T04`) |

### Reading any system through this DFD

When evaluating an unfamiliar AI feature, trace four paths on the diagram:

1. **Can untrusted data enter `LLM`?** (Web, shared Slack, PRs, support tickets, logs)
2. **Can private data enter `LLM` or `Tools`?** (Secrets, PII, private repos, internal docs)
3. **Can `LLM` reach an external sink or config file?** (Outbound HTTP, email, rendered Markdown, shell, `.vscode/`)
4. **Who holds the credentials?** (Does `Gate` verify scoped user authority per call, or does a service hold ambient `service_role` / broad PAT access?)

## 🔁 Classic analog · 🤖 Same DFD discipline as classic web apps

Classic web threat modeling draws boundaries between **browser → web server → database → third-party webhook** ([F04](../01-security-fundamentals/F04-trust-boundaries-dfd.md)). The AI DFD is identical, except the **LLM sits right behind the front door** with direct links to private storage, configuration files, and external APIs — so skipping the amber `Gate` turns Boundary 1 input directly into Boundary 3–5 impact.

## Common misconceptions

- **Misconception:** "The boundary between the user prompt and retrieved tool results lives inside the LLM." **Correction:** Inside the LLM there is no boundary (`P02`, `T01`). The boundary exists **outside** the LLM, where the harness decides what enters context and what actions are allowed after untrusted data has entered.
- **Misconception:** "If an agent has no `http_post` tool, it has no egress boundary." **Correction:** Rendered Markdown images and links in the user's chat UI are an external HTTP egress channel (`A05`, `B01`, [Lab L03](../labs/L03-markdown-image-exfil/README.md)).

## ✅ Check yourself

<details><summary>Question 1: Name the five trust boundaries in the canonical agent DFD.</summary>

1) External content → LLM context, 2) Third-party tool metadata / config → context, 3) LLM → tool execution, 4) Context → persistent memory / agent config, and 5) Context / tools → external egress & UI rendering.

</details>

<details><summary>Question 2: Why are agent configuration files (`.vscode/settings.json`, `.cursor/mcp.json`, hooks) marked as high-integrity assets in the DFD?</summary>

Because if untrusted input tricks the agent into editing its own config or auto-approve flags, the agent weakens or bypasses its own security boundary — as happened in `CVE-2025-53773` and `CVE-2025-54135` (`B05`).

</details>

<details><summary>Question 3: Which color in this primer's diagrams marks where deterministic security enforcement must happen?</summary>

Amber (`control` class) — representing policy gates, argument validators, egress filters, and reference monitors operating outside the model.

</details>

## Further reading

- [F04 · Trust boundaries & data-flow diagrams](../01-security-fundamentals/F04-trust-boundaries-dfd.md)
- [S00 · How to approach an AI security design review](../08-system-design/S00-design-review-method.md)
- [T04 · The lethal trifecta & the agents rule of two](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P10 · Coding agents & AI in the SDLC](P10-coding-agents-and-sdlc.md) · [📚 Part 2](README.md) · [Next: T01 · The code/data collapse ➡](../03-why-ai-breaks-security/T01-code-data-collapse.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
