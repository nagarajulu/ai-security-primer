<!-- asp:meta id=F06 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Secure design principles

> **ASP-F06** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

In 1975, Jerome Saltzer and Michael Schroeder wrote down eight enduring design principles for building secure computer systems. Almost fifty years later, every major AI agent breach maps straight back to violating one of those exact rules — alongside **defense in depth**, **fail-safe defaults**, and **zero trust**.

## 🧠 Everyday analogy

Good building codes do not tell architects how to react to one specific fire; they establish timeless rules — fire doors, sprinkler zones, outward-opening exits, non-flammable insulation — so that mistakes in one room do not burn down the whole building.

## The picture

```mermaid
flowchart LR
    classDef p fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef i fill:#ffebe9,stroke:#cf222e,color:#82071e

    LP["Least privilege"]:::p --> B4["Supabase service_role leak"]:::i
    FS["Fail-safe defaults"]:::p --> B13["No-auth localhost / Ray"]:::i
    CM["Complete mediation"]:::p --> B10["CLI prefix-only check"]:::i
    SP["Separation of privilege"]:::p --> B8["Production DB wiped"]:::i
    LM["Least common mechanism"]:::p --> B2["Shared context window"]:::i
    PA["Psychological acceptability"]:::p --> F21["Approval fatigue -> auto-click"]:::i
```

Six of Saltzer & Schroeder's 1975 design principles map directly to documented modern AI failures.

## How it works

### Saltzer & Schroeder's eight principles (1975), translated to AI

| # | Principle | Classic meaning | When AI systems break it | Breach example |
|---|---|---|---|---|
| 1 | **Economy of mechanism** | Keep security-critical code small and simple enough to inspect | Putting security checks inside a billion-parameter LLM instead of a tiny policy layer | [T02](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md) |
| 2 | **Fail-safe defaults** | Access is denied unless explicitly allowed | Shipping MCP tools or inference servers listening on `0.0.0.0` with no authentication | [B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) |
| 3 | **Complete mediation** | Check *every* access every time, not once or on a partial prefix | Checking only `argv[0]` (`grep`), or trusting an MCP server forever after install-time approval | [B10](../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md), [B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md) |
| 4 | **Open design** | Security must not depend on keeping algorithms or prompts secret | Hiding secrets or rules inside a system prompt ("never reveal this") | [A04](../04-attack-classes/A04-system-prompt-leakage/README.md), [Lab L01](../labs/L01-jailbreak-prompt-leak/README.md) |
| 5 | **Separation of privilege** | Require two independent conditions/approvals for sensitive operations | Letting one agent unilaterally wipe a production database or auto-approve its own rules | [B08](../06-breach-anatomies/B08-replit-db-deletion.md), [B05](../06-breach-anatomies/B05-agent-edits-own-guardrails.md) |
| 6 | **Least privilege** | Give every subject only the minimum rights needed for the current task | Running issue-triage agents with an all-repo PAT or Supabase `service_role` | [B02](../06-breach-anatomies/B02-github-mcp-toxic-flow.md), [B04](../06-breach-anatomies/B04-supabase-mcp.md) |
| 7 | **Least common mechanism** | Minimize shared resources across users or trust levels | Mixing untrusted web pages and private docs into one context window without isolation | [B01](../06-breach-anatomies/B01-echoleak.md) |
| 8 | **Psychological acceptability** | Controls must match how humans actually work so users don't bypass them | Bombarding developers with cryptic JSON approval modals until they switch on YOLO mode | [F21](F21-human-factors.md), [D06](../07-defenses/patterns/D06-human-in-the-loop.md) |

### Three companion principles

- **Defense in depth:** Layer independent controls (input canonicalization + session taint + argument guards + sandbox + egress filter + monitoring) so no single failure yields a breach ([D01](../07-defenses/patterns/D01-defense-in-depth-stack.md)).
- **Secure by default:** Out-of-the-box settings should protect users before anyone edits a YAML file (e.g., localhost auth on by default, read-only DB roles by default).
- **Zero trust:** Never assume a call is safe merely because it arrived over `127.0.0.1`, from an internal Slack channel, or from a peer sub-agent.

## 🤖 Why it matters for AI

Understanding these principles turns AI security from memorization into pattern recognition:

- When a developer complains about noisy popups, **Psychological acceptability** tells you why they'll disable the guard — and points to scoped, low-friction approvals (`D06`).
- When a framework claims "prompt secrecy keeps us safe," **Open design** flags it immediately before a leak happens (`L01`).

## Common misconceptions

- **Misconception:** "1970s operating-system papers are obsolete in the era of foundation models." **Correction:** Saltzer & Schroeder wrote about *trust, authority, and complexity* — none of which changed when the planner became a neural network.
- **Misconception:** "Defense in depth means stacking three redundant LLM prompt rules." **Correction:** True defense in depth uses **independent failure modes** across different layers (identity, deterministic policy, network, OS sandbox).

## ✅ Check yourself

<details><summary>Question 1: Which Saltzer & Schroeder principle explains why secrets should never live in a system prompt?</summary>

**Open design** (security should not rely on keeping prompts or rules secret) — plus **Economy of mechanism** (the prompt parser isn't a deterministic vault).

</details>

<details><summary>Question 2: Give an AI example of violating *Fail-safe defaults*.</summary>

Exposing a local inference API, Ray dashboard, or MCP Inspector proxy without authentication or Origin checks (`B13`), or defaulting an agent framework to `secrets_from_env=True` during serialization (`B12`).

</details>

<details><summary>Question 3: Why does *Psychological acceptability* matter for coding-agent security?</summary>

If every benign file read or edit triggers a complex approval dialog, users get fatigued and enable auto-approve / YOLO flags, removing human oversight when a dangerous command arrives.

</details>

## Further reading

- [J. H. Saltzer & M. D. Schroeder (1975), *The Protection of Information in Computer Systems*](https://doi.org/10.1109/PROC.1975.9939)
- [F10 · Least privilege & the confused deputy](F10-least-privilege-confused-deputy.md)
- [F11 · Reference monitors & TOCTOU](F11-reference-monitors-toctou.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F05 · Threat modeling](F05-threat-modeling.md) · [📚 Part 1](README.md) · [Next: F07 · Authentication ➡](F07-authentication.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
