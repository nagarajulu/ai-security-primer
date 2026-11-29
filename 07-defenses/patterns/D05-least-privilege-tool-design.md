<!-- asp:meta id=D05 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Least-privilege tool design

> **ASP-D05** · 🟡 201 · Family: tool design · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Most agent disasters don't happen because an AI outsmarted cryptography — they happen because engineers gave an AI **`exec_shell()`**, **`run_raw_sql()` with admin keys**, or **unrestricted production deletes** when the task only needed a narrow read RPC (`A07`, `T05`). Least-privilege tool design narrows *what actions exist*, *what underlying identities they use*, and *whether the agent can bypass confirmations*.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Bad["❌ Generic Power Tools<br/>run_sql(admin) · bash(cmd) ·<br/>write_any_file(path)"]:::untrusted -->|"Refactor to<br/>Least Privilege"| Narrow["🟨 Narrow Typed RPCs<br/>get_order(order_id) · search_docs(q)<br/>create_draft(diff)"]:::control
    Narrow -->|"pair with"| DB["🟩 Read-Only Role · Non-Prod Env ·<br/>Harness-Owned Confirm Flag"]:::trusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
```

Replacing broad general-purpose interpreters with narrow, typed, read-only-by-default tools backed by scoped infrastructure roles shrinks both malicious exploitation (`B04`) and accidental blasts (`B08`).

## How it works

### Five rules for designing safe agent tools

| Rule | Bad anti-pattern | Least-privilege replacement | Incident prevented |
|---|---|---|---|
| **1 · Task-specific RPCs > generic interpreters** | Exposing `run_sql(query)`, `bash(cmd)`, `python_eval(code)` | Expose `list_open_invoices(customer_id: UUID)` or parameterized templates (`F12`, `K15`) | `LLMMathChain` (`CVE-2023-29374`), Datadog Postgres SQLi |
| **2 · Read-only & low-scope credentials** | Connecting MCP tools using `service_role` admin keys or full org GitHub PATs | Issue per-user **RLS-enforced** tokens, DB `READ ONLY` users, or single-repo scopes (`K20`) | `Supabase MCP` (`B04`), `GitHub MCP` (`B02`) |
| **3 · Separate Dev from Prod strictly** | Same tool endpoint can `DROP`/`DELETE` production records (`B08`) | Agent tools touch isolated staging/branch clones only; prod deploys go via reviewed CI pipelines | Replit DB deletion (`B08`) |
| **4 · Idempotent & dry-run drafts (`reversibility`)** | `send_email()` sends immediately · `apply_patch()` overwrites blindly | Tool returns **`create_draft()`** or dry-run diff preview; separate explicit harness flow commits (`D06`) | Irreversible accidental mutations |
| **5 · Never accept consent/safety flags from LLM arguments** | Tool parameter `non_interactive: bool = False` lets LLM opt out of prompts | Enforcement policy flags live **strictly inside harness config** unreachable by the LLM (`F11`) | `AWS Strands Tools` (`CVE-2026-18733` / `CVE-2026-78379`) |

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Arbitrary code execution (`ASI05`), destructive prod mistakes (`B08`), and RLS bypasses via static admin tokens (`B04`) | Data exfiltration if an allowed narrow read tool + allowed outbound messaging tool coexist in one untrusted session (`T04`, requires `D04`) |
| Consent-gate parameter bypasses (`non_interactive=True`) controlled by model arguments | Bugs inside the tool binary itself (path traversal/SSRF inside allowed narrow parameters — add `K15`) |

## Costs & trade-offs

- **More bespoke wrappers upfront:** Writing 6 typed domain tools takes slightly more effort than exposing one `bash` tool or general DB admin MCP, yet dramatically reduces downstream review burden and security risk.
- **Reduced edge-case flexibility:** Narrow tools cannot improvise ad-hoc queries outside predefined schemas (though pairing isolated ephemeral sandboxes `K17` recovers ad-hoc code execution safely when needed).

## Where it comes from

- **Classic origin:** Saltzer & Schroeder **Principle of Least Privilege** (`1975`, `F06`, `F10`).
- **Modern tool-policy formalizations:** OWASP `LLM06:2025` (*Excessive Agency*) & `ASI02` (*Tool Misuse & Exploitation*), and **Progent (`K09`)** (*"Securing AI Agents with Privilege Control"*, `arXiv:2504.11703`).

## Related techniques

- [T05 · Excessive agency & blast radius](../../03-why-ai-breaks-security/T05-excessive-agency-blast-radius.md)
- [K09 · Progent](../techniques/K09-progent.md) · [K15 · Argument guards & schema validation](../techniques/K15-argument-guards.md) · [X09 · SDK & framework security cookbook](../../09-practice/sdk-security-cookbook.md)
- [B04 · Supabase MCP data exfiltration](../../06-breach-anatomies/B04-supabase-mcp.md) · [B08 · Production DB deletion](../../06-breach-anatomies/B08-replit-db-deletion.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D04 · Breaking the trifecta & applying the rule of two](D04-breaking-the-trifecta.md) · [📚 Part 7A](README.md) · [Next: D06 · Human-in-the-loop that works ➡](D06-human-in-the-loop.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
