<!-- asp:meta id=F04 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Trust boundaries & data-flow diagrams

> **ASP-F04** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

A **Data-Flow Diagram (DFD)** maps where data enters, gets processed, is stored, and leaves. A **trust boundary** is any line where data crosses between different privilege or trust levels — and every trust boundary demands validation or enforcement before data crosses it.

## 🧠 Everyday analogy

Airport security doesn't re-scan every coffee cup inside the departure lounge; it draws a sharp **security checkpoint line** between the public street and the sterile concourse. A trust boundary is that checkpoint line in software architecture.

## The picture

### 1 · Classic web-app DFD vs. AI agent DFD

```mermaid
flowchart LR
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    subgraph Web ["Classic Web App"]
        direction LR
        B["🌐 Browser<br/>(untrusted client)"]:::untrusted -->|"HTTP"| API["🟨 Server API<br/>(auth + SQL params)"]:::control --> DB["🗄️ Database"]:::secret
    end

    subgraph Agent ["AI Agent (harness owns boundary)"]
        direction LR
        Ext["🟥 Email / Web / PR"]:::untrusted -->|"raw text"| LLM["🧠 LLM Context<br/>(NOT a boundary)"]:::neutral -->|"proposed tool call"| Gate["🟨 Harness / Policy Gate"]:::control --> Tools["🗄️ Files / DB / Egress"]:::secret
    end
    style Web fill:none,stroke:#1a7f37,stroke-width:2px,stroke-dasharray:6 4
    style Agent fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
```

In a classic web app, the backend API separates untrusted browsers from the database; in a naive AI agent, untrusted text enters the LLM context directly beside private tools.

## How it works

### Standard DFD elements

| Element | What it represents | AI system examples |
|---|---|---|
| **External entity** | Users, outside services, attackers outside your control | End user, external email sender, GitHub PR author, remote MCP server |
| **Process** | Code transforming inputs into outputs | LLM harness, RAG retriever, tool proxy, MCP server |
| **Data store** | Persistent files, caches, databases | Vector DB, long-term agent memory, `.env`, `.cursor/mcp.json` |
| **Data flow** | Arrows carrying payloads between elements | Prompt text, `tools/list` schema, JSON-RPC `tools/call`, HTTP response |
| **Trust boundary** | Red dashed border separating trust levels | Internet ↔ Harness, Untrusted Doc ↔ LLM Context, LLM ↔ Local Shell |

### Three rules when drawing an AI DFD

1. **Follow the untrusted bytes:** Every arrow from an external user, email, issue, or third-party server must cross a visible trust boundary before triggering code or modifying state.
2. **Never draw a trust boundary *inside* the LLM:** An LLM cannot enforce trust boundaries inside one prompt (`P02`, `T01`). Draw the boundary around the **harness** and **tool gates** instead.
3. **Include implicit outputs:** Browser rendering of Markdown or terminal ANSI output is a real data flow leaving your process toward the user's machine (`B01`).

## 🤖 Why it matters for AI

- **Design reviews start here:** Step 3 of [ASP-S00](../08-system-design/S00-design-review-method.md) draws the DFD before discussing mitigations.
- **Canonical template:** [P11 · Where the trust boundaries are in an AI system](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md) gives the exact five-boundary diagram reused across every breach anatomy and secure architecture case study in this primer.

## Common misconceptions

- **Misconception:** "Only network boundaries (like firewalls between VPCs) are trust boundaries." **Correction:** Inside a single laptop, an AI IDE agent crosses trust boundaries between a cloned GitHub repo (`untrusted`), `.vscode/settings.json` (`high-integrity config`), and your `~/.ssh` folder (`secret`).
- **Misconception:** "Data-flow diagrams are bureaucracy for compliance." **Correction:** A 5-minute sketch on a whiteboard exposes lethal-trifecta paths immediately that 50 pages of prose hide.

## ✅ Check yourself

<details><summary>Question 1: What are the five basic elements of a Data-Flow Diagram?</summary>

External entities, processes, data stores, data flows (arrows), and trust boundaries.

</details>

<details><summary>Question 2: Why is `tools/list` from a third-party MCP server a trust-boundary crossing?</summary>

Because strings authored by the external server cross straight into the LLM's system instructions without the user seeing the raw metadata (`B03`).

</details>

<details><summary>Question 3: If an agent only reads local files cloned from GitHub, why is there still a trust boundary?</summary>

Cloned repositories contain untrusted third-party code, issues, READMEs, and config files (`.cursorrules`, `.vscode/tasks.json`) authored by outsiders.

</details>

## Further reading

- [P11 · Where the trust boundaries are in an AI system](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)
- [F05 · Threat modeling](F05-threat-modeling.md)
- [S00 · How to approach an AI security design review](../08-system-design/S00-design-review-method.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F03 · CIA triad, AAA & friends](F03-cia-aaa.md) · [📚 Part 1](README.md) · [Next: F05 · Threat modeling ➡](F05-threat-modeling.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
