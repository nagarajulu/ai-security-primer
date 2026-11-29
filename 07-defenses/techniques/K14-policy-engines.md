<!-- asp:meta id=K14 level=201 status=draft last_reviewed=2026-11 template=technique -->
# Deterministic policy engines at the tool boundary

> **ASP-K14** · 🟡 201 · Family: policy · Maturity: ✅ production · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

System prompts ask politely; **deterministic Policy Enforcement Points (PEP) and Policy Decision Points (PDP)** decide mathematically outside the model (`F08`, `F11`, `T02`). Whether backed by **OPA (Rego)**, **AWS Cedar**, or clean Python classes (`labkit.policy`), every candidate `tool_call` emitted by an LLM passes through deterministic authorization logic **before touching files, databases, or APIs**.

## The picture

```mermaid
flowchart LR
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    LLM["🧠 LLM (Untrusted Planner)"]:::neutral -->|"tool_call(name, args)"| PEP["🟨 Tool Proxy / Harness (PEP)<br/>Always invoked · Tamper-proof"]:::control
    PEP -->|"queries caller identity + session state + args"| PDP["🟨 Policy Engine (PDP)<br/>OPA / Cedar / Python rules"]:::control
    PDP -->|"ALLOW"| Exec["🟩 Execute Tool Safely"]:::trusted
    PDP -->|"DENY + log reason"| Drop["🛡️ Reject Before Execution"]:::untrusted
    linkStyle 2 stroke:#1a7f37,stroke-width:2px
    linkStyle 3 stroke:#cf222e,stroke-width:3px
```

Separating the **Policy Decision Point (`OPA` / `Cedar` / `Policy.check`)** from LLM prompts implements Anderson's Reference Monitor (`F11`) deterministically at the exact tool boundary.

## How it works

### Three ingredients of a real tool-boundary PEP/PDP (`F08`, `F11`)

1. **Centralized interception (Complete Mediation):** Every tool call, MCP `tools/call`, `resources/read`, webhook sink, and sub-agent hop funnels through the Policy Enforcement Point (no backdoor unmediated helpers).
2. **Inputs passed to the Policy Engine (`PDP`):**
   - **Verified Caller & Agent Identity:** `user_id`, `tenant_id`, `role`, `OAuth scopes` (never trusting identity claimed inside prompt prose).
   - **Action & Canonical Arguments:** `tool_name`, `resolved_path`, `parsed_sql_ast`, `resolved_ip` (`F13`).
   - **Session State & Taint:** `saw_untrusted`, `saw_secret`, `tool_hash_pin` (`K13`, `K16`).
3. **Declarative, versioned policies (`OPA` / `Cedar` / Python):**

   ```text
   permit(principal, action == Action::"read_doc", resource)
   when {
     principal.tenant == resource.tenant &&
     !context.session_tainted_by_untrusted_web
   };
   ```

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| All unauthorized tool invocations (`A07`), cross-tenant data access (`A11`), business-logic violations (`$1` car quote, `A01`), and off-policy tainted sinks (`T04`) | Exfiltration via channels **outside** the tool interceptor (such as unguarded Markdown image links rendered directly inside the browser without `K21`) |
| Prompt bypasses attempting to disable checks (when policy & config files stay outside the agent's writable paths, `A10`) | Misconfigurations written by humans directly into policy rules (always pair with unit & adversarial tests `K29`) |

## Costs & trade-offs & production reality

- **Millisecond evaluation speed:** Local OPA/Cedar/Python checks execute in microseconds to ~2 ms — invisible next to LLM generation time.
- **Taint hygiene, parallel-tool ordering & fail-closed PDP modes (`P05`, `K13`):** Avoid naive session-wide boolean taint locks (`if session.tainted: block`) without explicit sub-session resets, draft-only downgrades (`S01`), or content-bound declassification gates (`T04`, `D03`, `D04`), or users hit false lockouts within minutes! In async loops emitting parallel `tool_calls` (`P05`), pre-taint the entire batch before dispatching any sink (`no TOCTOU race`), fail **closed** on PDP or distributed taint-store timeouts for privileged/egress calls, and watch stale PDP attribute caches during ACL revocations (`F08`).

## Where it comes from

- **Architectural foundations:** Anderson (1972, *Reference Monitor*, `F11`), NIST ABAC / XACML (`PEP` / `PDP`, `F08`).
- **Production engines:** Open Policy Agent (**OPA** / Rego, CNCF Graduated) and **Cedar** (open-source policy language with automated reasoning verification); practiced directly via `labkit.policy.Policy` across every Break-and-Fix lab (`L01`–`L21`).

## Related techniques

- [F08 · Authorization models](../../01-security-fundamentals/F08-authorization-models.md) · [F11 · Reference monitors, complete mediation & TOCTOU](../../01-security-fundamentals/F11-reference-monitors-toctou.md)
- [K09 · Progent](K09-progent.md) · [K13 · Taint tracking](K13-taint-tracking.md) · [K15 · Argument guards](K15-argument-guards.md) · [X09 · SDK & framework security cookbook](../../09-practice/sdk-security-cookbook.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K13 · Taint tracking & session labels](K13-taint-tracking.md) · [📚 Part 7B](README.md) · [Next: K15 · Argument guards & schema validation ➡](K15-argument-guards.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
