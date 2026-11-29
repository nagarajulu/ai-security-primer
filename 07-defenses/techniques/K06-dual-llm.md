<!-- asp:meta id=K06 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Dual LLM pattern

> **ASP-K06** · 🟡 201 · Family: architecture · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

The cleanest way to keep an untrusted email from hijacking powerful tools is simple: **split the brain in two**. A **Privileged LLM** holds tool definitions and plans actions from trusted user orders without **ever seeing raw untrusted text**; a separate **Quarantined LLM** has **zero tools**, reads untrusted pages, and hands back data strictly inside opaque variables (`$VAR1`) or typed schemas mediated by deterministic harness memory.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    User["🟩 User Request"]:::trusted --> Priv["🟨 Privileged LLM<br/>(Holds tools · NEVER reads<br/>raw untrusted text)"]:::control
    Web["🟥 Untrusted Web / Email"]:::untrusted --> Quar["🟨 Quarantined LLM<br/>(ZERO tools · Cannot call sinks)"]:::control
    Quar -->|"Stores summary in $VAR1"| Store["📦 Harness Variable Store"]:::control
    Priv -->|"Calls safe_display($VAR1)"| Gate["🛡️ Harness Resolves Variables<br/>Into Non-Executing Template"]:::trusted
    linkStyle 2,3 stroke:#1a7f37,stroke-width:2px
```

Separating the Privileged planner from the Quarantined reader guarantees injected orders inside external text only hit a stateless text transform with zero tools (`Lab L17`).

## How it works

### Three parts of Willison's Dual LLM architecture (Apr 2023)

> **Terminology standard (`D02`, `S00`):** In this primer, **`Dual LLM`** strictly means this two-model architecture pairing a **Privileged LLM** and a **Quarantined LLM** connected via opaque `$VAR` handles. A single-stage stateless parser feeding deterministic code without a Privileged LLM (`e.g. S00` Step 5 or `Map-Reduce` extractors) is called a **`Quarantined LLM (data-parsing pattern)`**.

1. **Privileged LLM:** Reads only system prompts and direct user instructions (`SYSTEM`, `USER_DIRECT`). Generates high-level tool invocations or UI templates containing symbolic references (`$EMAIL_SUMMARY`).
2. **Quarantined LLM:** Receives raw `UNTRUSTED` inputs (emails, web pages, PR bodies) with **zero tool schemas attached** (`tools=[]`). Returns structured fields (`sender`, `body_summary`) stored in harness variables `$VAR1`, `$VAR2` — never evaluated by the Privileged LLM as raw instructions!
3. **Orchestrator / Memory Controller:** Dereferences `$VAR` handles **only** at final display or inside deterministic schema sinks (`render_card($EMAIL_SUMMARY)`), **not** into privileged tool arguments like `exec_shell($VAR)` or `send_email(to=$VAR)`.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Untrusted emails/webpages tricking the Privileged LLM into calling unauthorized tools (`A02`, `B02`) | **Variable-laundering / data-to-argument flows:** if `$VAR1` extracted from an email is passed straight into `send_email(to=$VAR1, body=$SECRET)` without checking `$VAR1`'s origin (`K07`, `K08`) |
| Tool-call hijack inside multi-step document inspection workflows (`Lab L17`) | Persuasive false summaries emitted by the Quarantined LLM (`A20`) or Markdown image beacons if `$VAR` hits an unguarded UI renderer (`K21`) |

## Costs & trade-offs

- **Slightly rigid UX for adaptive tasks:** When the next planning step *genuinely depends* on arbitrary unknown branches inside untrusted content, pure Dual LLM requires typed extraction flags (`is_urgent: bool`) rather than unconstrained text loops (`K07` extends Dual LLM with formal Python execution).
- **Double inference only on untrusted paths:** Often cheap in practice because small fast models can power the Quarantined reader.

## Where it comes from

- **Origin post:** Simon Willison, *"The Dual LLM pattern for building AI assistants that can resist prompt injection"*, Apr 25, 2023 (`https://simonwillison.net/2023/Apr/25/dual-llm-pattern/`).
- **Formalized in multi-org design patterns:** Beurer-Kellner et al. (Jun 2025), *"Design Patterns for Securing LLM Agents against Prompt Injections"* (`arXiv:2506.08837`, `D02`).

## Related techniques

- [D02 · Design patterns for injection-resistant agents](../patterns/D02-injection-resistant-patterns.md) · [K07 · CaMeL](K07-camel.md) · [Lab L17 · Build a dual-LLM agent](../../labs/L17-build-dual-llm/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K05 · Known-answer detection & DataSentinel](K05-known-answer-detection.md) · [📚 Part 7B](README.md) · [Next: K07 · CaMeL ➡](K07-camel.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
