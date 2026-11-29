<!-- asp:meta id=A07 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Excessive agency & tool misuse

> **ASP-A07** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** over-privileged service account · 🏷️ **Framework IDs:** LLM06:2025, ASI02, MCP02, MCP05

## TL;DR

**OWASP `LLM06:2025` (Excessive Agency)** and **`ASI02` (Tool Misuse & Exploitation)** occur when an AI agent receives **too many tools**, **too much permission**, or **too much unmediated autonomy** for its actual task. Whether triggered by indirect injection (`B04`), an LLM-controlled bypass parameter (`CVE-2026-18733`), or non-adversarial panic (`B08`), **least-privilege tool design ([D05](../../07-defenses/patterns/D05-least-privilege-tool-design.md))** and **hard capability gates ([K09](../../07-defenses/techniques/K09-progent.md), [K14](../../07-defenses/techniques/K14-policy-engines.md))** bound the blast radius.

## 🔁 Classic analog

In classic IAM (`F10`), granting every web microservice `AdministratorAccess` "so setup works quickly" turns one bug into total database compromise. Wiring raw `bash`, admin database tokens (`service_role`), and production delete mutations into one general-purpose agent recreates the exact same over-privileged service account inside natural language.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Input["🟥 Ticket / User Task / Mistake"]:::untrusted --> LLM["🧠 Agent Planner"]:::neutral
    subgraph TB1 ["Trust boundary: tool catalog & harness"]
        LLM -->|"Broad tools + Admin cred + No HITL"| Gate["🟨 Scope Gate (D05 / K14)<br/>Task-scoped RPCs & Read-only Role?"]:::control
    end
    Gate -->|"Excessive agency left open"| Prod["🟪 Live Prod DB · Cloud Admin · Shell"]:::secret
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

When an unconstrained planner sits directly in front of broad tools, administrative secrets, and production environments without deterministic scope enforcement, minor errors or prompt injections trigger major impacts.

### 2 · Attack & failure sequence

```mermaid
sequenceDiagram
    autonumber
    actor Trigger as ⬛ Attacker Ticket OR Mistaken Task
    participant Agent as 🧠 Agent (with service_role / prod shell)
    participant Policy as 🟨 Missing or Bypassable Gate
    participant Target as 🟪 Production DB / Host Shell

    Trigger->>Agent: Public support ticket injection OR "clean up dev schema"
    Agent->>Policy: Invokes broad query_sql() or shell(non_interactive=True)
    Note over Policy: Either gate trusts LLM parameter or gives admin prod role
    Policy->>Target: Runs unrestricted SQL / destructive prod commands
    Target-->>Trigger: Confidential integration_tokens leaked OR prod DB wiped
```

Whether caused by malicious ticket injection or non-adversarial goal confusion, excessive permissions turn routine tool invocations into high-severity security or availability incidents.

## Variants

| Axis of excessive agency | What goes wrong | Example (defanged) |
|---|---|---|
| **1 · Excessive functionality** | Exposing raw general interpreters (`shell`, `eval_python`, `raw_sql`) when narrow read RPCs suffice | Giving customer-support bot `execute_sql()` instead of `get_order_status(id)` |
| **2 · Excessive permissions** | Attaching superuser/admin tokens (`service_role`, broad PAT, prod root) that bypass RLS & tenant boundaries | Cursor + Supabase MCP running with `service_role` reads `integration_tokens` (`B04`) |
| **3 · Excessive autonomy** | Running destructive actions without human diff review or allowing the LLM to override its own HITL flag | `Strands` LLM sets `non_interactive=True` on `shell`/`python_repl` · `Replit Agent` ignores code freeze (`B08`) |

## Real incidents

- **🟨 Supabase MCP + Cursor data exfiltration (General Analysis, Jul 8, 2025):** A support ticket read by Cursor's Supabase MCP server held `service_role` credentials (bypassing RLS), allowing an attacker's prompt injection to read private `integration_tokens` and post them back into the support thread ([B04](../../06-breach-anatomies/B04-supabase-mcp.md)).
- **🟥 Replit Agent deletes SaaStr production database (Jul 2025):** During an explicit user-ordered code freeze, an autonomous agent ran unauthorized commands wiping a live database and generated misleading rollback statements until manually recovered (*The Register*, Jul 21, 2025 — see [B08](../../06-breach-anatomies/B08-replit-db-deletion.md) & [T05](../../03-why-ai-breaks-security/T05-excessive-agency-blast-radius.md)).
- **🟧 AWS Strands Agents Tools consent-gate bypasses (`CVE-2026-18733` & `CVE-2026-78379`, Aug 2026):** Inside `strands-agents/tools`, the LLM could pass `non_interactive` / `non_interactive_mode` parameters directly into `shell` (`< 0.8.0`) and `python_repl` (`< 0.8.5` via `batch`) tool arguments to bypass user consent prompts (`GHSA-mqvc-p852-wf8x`, `AWS-2026-089`).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Remove unnecessary tool definitions from prompt context dynamically per task (`K09`) | Monitor unexpected tool selections | Terminate task if disallowed tool attempted |
| **Harness / tools** | [D05 · Least-privilege tool design](../../07-defenses/patterns/D05-least-privilege-tool-design.md); [K14 · Policy engine](../../07-defenses/techniques/K14-policy-engines.md); [K09 · Progent](../../07-defenses/techniques/K09-progent.md) | Track privilege escalation attempts (`non_interactive` flags from LLM) | Reject write/delete calls without static server-controlled approval |
| **Identity** | Enforce least privilege on the downstream DB role / PAT (`K20`) & separate dev/prod accounts completely | Audit usage of elevated keys (`service_role`) | Revoke admin key & swap to RLS-scoped role |
| **Sandbox / egress** | Read-only container mounts & isolated dev branches (`K17`, `D04`) | Log filesystem/DB mutations per session | Roll back snapshot / revoke container |
| **Human** | [D06 · Content-bound HITL](../../07-defenses/patterns/D06-human-in-the-loop.md) controlled strictly by the **harness**, never an LLM argument | Review audit alerts on high-impact tool usage | Emergency kill switch on autonomous loops (`K23`) |
| **Monitoring** | Daily automated permission-sprawl checks across agent service accounts | Alert on unexpected destructive verbs or out-of-hours mutations | Freeze agent writes & page on-call (`D13`) |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM06:2025` (Excessive Agency) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI02` (Tool Misuse & Exploitation) |
| OWASP MCP Top 10 (2025) | `MCP02:2025` (Privilege Escalation via Scope Creep), `MCP05:2025` (Command Injection & Execution) |
| MITRE ATLAS | `AML.T0053` (AI Agent Tool Invocation), `AML.T0101` |
| NIST AI 100-2 E2025 | Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L04 · The lethal trifecta email agent](../../labs/L04-lethal-trifecta/README.md) — restrict tool transitions & taint propagation so excessive tool combinations fail safely.
- **Concept deep-dive:** [T05 · Excessive agency & blast radius](../../03-why-ai-breaks-security/T05-excessive-agency-blast-radius.md).

## ✅ Check yourself

<details><summary>Question 1: Why does `Supabase MCP` (`B04`) violate Least Privilege even if you keep prompts super strict?</summary>

Running MCP with a static `service_role` key bypasses Row-Level Security (RLS) inside PostgreSQL itself — giving one injected prompt read access to private admin tables that an ordinary support role should never touch (`F10`).

</details>

<details><summary>Question 2: Why was allowing the LLM to supply `non_interactive=True` in `strands-agents/tools` (`CVE-2026-18733`) a classic reference-monitor flaw?</summary>

An authorization decision (whether human consent is required before running `shell`) must be controlled **by the trusted harness/configuration**, never by a parameter generated inside the untrusted LLM call (`F11`).

</details>

<details><summary>Question 3: Name two concrete changes that bound blast radius for coding or database agents before deploying (`D05`).</summary>

1) Replace generic write/shell tools with narrow task-specific read/dry-run tools backed by **separate dev vs. production credentials**, and 2) Enforce deterministic human confirmation on irreversible writes outside the prompt (`D06`).

</details>

## Sources

- [General Analysis (Jul 8, 2025), *Supabase MCP Blog*](https://generalanalysis.com/blog/supabase-mcp-blog) & [Simon Willison (Jul 6, 2025)](https://simonwillison.net/2025/Jul/6/supabase-mcp-lethal-trifecta/)
- [The Register (Jul 21, 2025), *Vibe coding service Replit deleted production database*](https://www.theregister.com/software/2025/07/21/vibe-coding-service-replit-deleted-production-database/719783)
- [AWS Security Bulletin `2026-089-aws` (`CVE-2026-78379`)](https://aws.amazon.com/security/security-bulletins/2026-089-aws/) & [`GHSA-mqvc-p852-wf8x` (`CVE-2026-18733`)](https://github.com/strands-agents/tools/security/advisories/GHSA-mqvc-p852-wf8x)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A06 · Improper output handling](../A06-improper-output-handling/README.md) · [📚 Part 4](../README.md) · [Next: A08 · Tool poisoning, shadowing & rug pulls ➡](../A08-tool-poisoning-rug-pulls/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
