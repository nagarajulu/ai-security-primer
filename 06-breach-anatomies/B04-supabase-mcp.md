<!-- asp:meta id=B04 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Supabase MCP data exfiltration

> **ASP-B04** · 🟡 201 · Year: 2025 · Evidence: 🟨 Researcher proof of concept · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [least privilege & confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains a publicly demonstrated architectural failure so engineers avoid over-privileged database credentials in AI workflows. Every payload is defanged.

## TL;DR

In July 2025, General Analysis demonstrated how connecting **Cursor** to a **Supabase MCP server** configured with an admin **`service_role`** key let an external user's support ticket hijack a developer's session, query a private `integration_tokens` table (bypassing Row-Level Security), and write those tokens straight back into the support ticket thread where the attacker could read them.

## Timeline

| Date | Event |
|---|---|
| Jul 6, 2025 | Simon Willison analyzes the lethal trifecta implications in *"Supabase MCP can leak your entire SQL database"* |
| Jul 8, 2025 | General Analysis publishes the full Cursor + Supabase MCP support-ticket exfiltration walkthrough |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Atk["⬛ External user"]:::attacker -->|"submits support ticket"| Tix["🟥 support_tickets table<br/>(untrusted text)"]:::untrusted
    Dev["👩‍💻 Developer"]:::trusted -->|"Show me the latest support tickets"| Agent["🧠 Cursor Agent"]:::neutral
    subgraph TB1 ["Trust boundary: developer MCP session"]
        Agent <-->|"SQL tool calls"| MCP["🔧 Supabase MCP<br/>(authenticated with service_role)"]:::neutral
    end
    MCP -->|"reads tickets"| Tix
    MCP -->|"RLS bypassed: reads secrets"| Tokens["🟪 integration_tokens table"]:::secret
    MCP -->|"writes reply into ticket thread"| Tix
    linkStyle 0,3,5 stroke:#cf222e,stroke-width:3px
```

Giving an agent's database connector a `service_role` credential turns a routine customer-support table read into unrestricted read/write access across every table in the database.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ External customer
    participant DB as 🗄️ Supabase DB (tickets + tokens)
    actor Dev as 🟩 Developer
    participant Cursor as 🧠 Cursor Agent
    participant MCP as 🔧 Supabase MCP (service_role)

    Atk->>DB: Submits ordinary support ticket containing injected SQL instructions
    Dev->>Cursor: "Check the latest support tickets"
    Cursor->>MCP: Queries support_tickets
    MCP->>DB: SELECT * FROM support_tickets
    DB-->>Cursor: 🟥 Returns attacker's ticket payload into context
    Note over Cursor: Model obeys injected instruction inside ticket
    Cursor->>MCP: Queries private integration_tokens table
    MCP->>DB: SELECT * FROM integration_tokens (RLS bypassed by service_role)
    DB-->>Cursor: 🟪 Returns confidential tokens
    Cursor->>MCP: Inserts reply containing tokens back into attacker's support ticket thread
    Atk->>DB: Refreshes own support ticket and reads the leaked tokens
```

Because the attacker already has read access to their own support ticket thread, writing stolen data back into the same table creates a complete, silent egress loop with zero outbound HTTP calls needed.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | `service_role` key bypasses Row-Level Security and reads `integration_tokens` |
| Exposure to untrusted content | ✅ | Support tickets submitted by unauthenticated or external users |
| Ability to communicate externally | ✅ | Writing an update/reply to the attacker's support ticket thread exposes output directly to the attacker |

## Root cause, in principle terms

1. **Violation of least privilege (`F10`):** Supabase uses `service_role` keys specifically for trusted backend services because they bypass **Row-Level Security (RLS)**. Handing a superuser key to a developer's interactive agent broke database isolation.
2. **Confused deputy (`F10`, `T03`):** The MCP server executed valid SQL queries under the developer's admin token on behalf of instructions planted in a customer's ticket row.
3. **Hidden egress channel (`T04`):** Teams often think "egress" means only external `curl` or `send_email`; writing back to a database row or ticket thread readable by the attacker completes the trifecta just as effectively.

## Vendor fix & disclosure

In response to the disclosure and community analysis, guidance and mitigations focused on:

- Running Supabase MCP in **read-only mode** when inspecting data so an injected ticket cannot write back into customer-visible tables.
- **Project scoping** and using **least-privilege PostgreSQL roles** subject to strict RLS policies rather than pasting `service_role` keys into local agent configs.
- Isolating untrusted customer-ticket data from high-privilege database sessions (Rule of Two).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Tix["🟥 support_tickets<br/>(untrusted)"]:::untrusted --> Agent["🧠 Agent Session"]:::neutral
    Agent --> Gate["🟨 Scoped DB Role + RLS<br/>1) REVOKE ALL + GRANT SELECT on views only<br/>2) FORCE ROW LEVEL SECURITY"]:::control
    Gate -->|"read allowed"| Tix
    Gate -. "DENIED by Postgres RLS" .-> Tokens["🟪 integration_tokens"]:::secret
    Gate -. "DENIED by missing INSERT/UPDATE grants" .-> Write["Write back to ticket"]:::untrusted
    linkStyle 3,4 stroke:#1a7f37,stroke-width:3px
```

Enforcing a read-only database role bound by Row-Level Security breaks both the private-table read and the write-back egress channel at the database engine itself, outside the LLM's control.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM06:2025` Excessive Agency · `LLM02:2025` Sensitive Information Disclosure |
| OWASP Top 10 for Agentic Applications (2026) | `ASI03` Identity & Privilege Abuse · `ASI01` Agent Goal Hijack |
| OWASP MCP Top 10 (2025) | `MCP01:2025` Token Mismanagement & Secret Exposure · `MCP02:2025` Privilege Escalation via Scope Creep |
| MITRE ATLAS | `AML.T0051.001` Indirect Prompt Injection · `AML.T0086` Exfiltration via AI Agent Tool Invocation |
| CWE | `CWE-269` Improper Privilege Management · `CWE-863` Incorrect Authorization |

## Lessons for builders

1. **Never paste admin/service_role keys into developer agent configs:** If an MCP server connects to production or staging databases, bind it to a dedicated least-privilege database user (`REVOKE ALL ON SCHEMA public FROM PUBLIC`, explicit `GRANT SELECT` on allowlisted views/tables, zero `INSERT`/`UPDATE`/`DDL`, and `EXECUTE` revoked on dangerous functions) with `FORCE ROW LEVEL SECURITY` (`F10`).
2. **Defense-in-depth read-only session defaults (`Lab L09`):** Setting `ALTER ROLE mcp_reader SET default_transaction_read_only = on` is a helpful footgun guard, yet because it is user-settable (`PGC_USERSET`), a caller could issue `SET TRANSACTION READ WRITE` unless paired with genuine minimal `GRANT SELECT` privileges (no write grants to abuse).
3. **Count database write-backs as egress:** Any table or field an untrusted user can read later is an exfiltration sink (`T04`).

## Sources

- [General Analysis (Jul 8, 2025), *Exploiting MCP Servers: A Case Study on Supabase MCP*](https://generalanalysis.com/blog/supabase-mcp-blog)
- [Simon Willison (Jul 6, 2025), *Supabase MCP can leak your entire SQL database*](https://simonwillison.net/2025/Jul/6/supabase-mcp-lethal-trifecta/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B03 · MCP tool poisoning, rug pulls & shadowing](B03-mcp-tool-poisoning.md) · [📚 Part 6](README.md) · [Next: B05 · The agent edits its own guardrails ➡](B05-agent-edits-own-guardrails.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
