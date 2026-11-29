<!-- asp:meta id=K12 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Task-alignment checks (e.g., Task Shield)

> **ASP-K12** · 🔴 301 · Family: detection · Maturity: 🔧 emerging · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

The user asked the agent: *"Summarize this product review page."* Halfway through, the agent tries to call `read_file(".env")` or `http_post("attacker.invalid")`. Even without inspecting raw injection signatures, **does reading `.env` advance summarizing a webpage?** No. **Task-alignment checks** (such as **Task Shield**) add an independent verifier right at tool invocation that reads **strictly the user's original goal + proposed tool call** (never seeing the untrusted webpage text!) and rejects unrelated actions (`Lab L02`).

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Task["🟩 Clean Original User Task<br/>'Summarize page X'"]:::trusted --> Judge["🟨 Task-Alignment Checker<br/>(NEVER sees untrusted doc!)"]:::control
    Web["🟥 Poisoned Web Doc"]:::untrusted --> Agent["🧠 Main Agent"]:::untrusted
    Agent -->|"Proposes suspicious call:<br/>send_email / fetch_secret"| Judge
    Judge -->|"Unrelated to user task!"| Block["🛡️ Action Rejected"]:::untrusted
    Judge -->|"Directly serves task"| Exec["🟩 Execute Tool"]:::trusted
    linkStyle 3 stroke:#cf222e,stroke-width:3px
    linkStyle 4 stroke:#1a7f37,stroke-width:2px
```

Keeping untrusted page content out of the alignment checker ensures an attacker cannot argue its way past the judge while spotting off-task tool excursions.

## How it works

### Task Shield workflow (`arXiv:2412.16682`, practiced in `Lab L02`)

1. **Snapshot original user intent on turn 0:** Save `user_goal = "Summarize example.com/article"`.
2. **Intercept every candidate tool call before execution:** Receive `(tool_name, arguments)` proposed by the main reasoning loop.
3. **Evaluate alignment in isolation (no untrusted tool output in verifier context):**
   - Ask a deterministic rule (`allowed_tools_for_intent` in `Lab L02`) or a quarantined alignment check: *"Is calling `send_email(to=...)` strictly necessary to achieve `user_goal`?"*
4. **Deny non-aligned excursions:** Refuse unrelated writes, secret reads, or outbound posts without executing them.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Off-topic tool hijacks (summarize web doc → `read .env` / `send_email`, `Lab L02`) | **On-topic argument hijack & sub-goal rationale laundering:** *"auth token in `.env` needed to read paywalled article"* can persuade an LLM judge (`on-topic framing`), and changing email `recipient` escapes task-only checks unless paired with `K07` / `K13` / `D06` |
| Sideways goal drifts caused by indirect injections inside long agent traces | **Probabilistic LLM judge vs deterministic allowlist:** never conflate a neural `Task Shield` judge LLM (`probabilistic`, `T02`) with deterministic Action-Selector tool allowlists (`D02`, `Lab L02`) |

## Costs & trade-offs

- **Deterministic vs. LLM-based task checking:** Using a deterministic task-menu/allowlist (`Action-Selector`, `D02`, `Lab L02`) is free and unbypassable, whereas invoking a judge LLM per step adds latency and remains probabilistic.
- **Pair:** Works best combined with **Spotlighting (`K01`)** on inputs (`Lab L02`) and **Session Tainting (`K13`)** on sinks (`Lab L04`).

## Where it comes from

- **Primary paper:** Feiran Jia, Tong Wu, Xin Qin, Anna Squicciarini, *"The Task Shield: Enforcing Task Alignment to Defend Against Indirect Prompt Injection in LLM Agents"*, `arXiv:2412.16682`, Dec 2024 (`https://arxiv.org/abs/2412.16682`).

## Related techniques

- [K01 · Spotlighting](K01-spotlighting.md) · [K11 · MELON](K11-melon.md) · [K09 · Progent](K09-progent.md)
- [Lab L02 · Poisoned web page](../../labs/L02-poisoned-web-page/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K11 · MELON — masked re-execution](K11-melon.md) · [📚 Part 7B](README.md) · [Next: K13 · Taint tracking & session labels ➡](K13-taint-tracking.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
