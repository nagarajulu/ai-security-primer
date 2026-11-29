<!-- asp:meta id=D04 level=101 status=reviewed last_reviewed=2026-11 template=technique -->
# Breaking the trifecta & applying the rule of two

> **ASP-D04** · 🟢 101 · Family: architecture · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

You do not need perfect prompt-injection detection to make an agent safe against silent data exfiltration. Under Simon Willison's **Lethal Trifecta** (`T04`) and Meta AI's **Agents Rule of Two** (Oct 2025), any agent session holding **at most two** of the three properties — **(1) private data**, **(2) untrusted content**, **(3) external communication** — cannot exfiltrate sensitive state silently. Design each task session to drop one leg, or split a 3-leg workflow into two separate 2-leg sessions (`Lab L04`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Bad["❌ Before: One Session Holds All 3<br/>Private + Untrusted + Egress"] -->|"1 · Drop Egress"| S1["🟩 Session A: Summarize Only<br/>(Private + Untrusted · 0 Egress)"]:::trusted
    Bad -->|"2 · Drop Private OR Untrusted"| S2["🟨 Session B: External Post / Reply<br/>(Private OR Untrusted · Egress Enabled)"]:::control
    Bad -->|"3 · Dynamic Runtime Taint (K13)"| S3["🟨 Lock Sinks the Moment<br/>Private & Untrusted Mix"]:::control
    linkStyle 0,1,2 stroke:#1a7f37,stroke-width:2px
```

Removing just one leg from a single agent session — either statically via separate tool profiles or dynamically via session taint tracking (`K13`) — breaks the entire exfiltration chain regardless of model cleverness.

## How it works

### Three practical engineering patterns

1. **Static tool-profile drop (pick ≤ 2 permanently per agent):**
   - *Inbox/PR summarizer:* Can read `UNTRUSTED` emails/issues + `PRIVATE` docs, yet has **zero outbound HTTP/email/Markdown-image tools** (Leg 3 dropped).
   - *Public web/issue triage bot:* Can inspect `UNTRUSTED` public GitHub issues + post public comments (`Egress`), yet connects with a token scoped **only to that one public repo** (`Invariant` recommendation in `B02`, Leg 1 dropped).
   - *Weekly executive report mailer:* Reads `PRIVATE` internal metrics + calls `send_email` (`Egress`), yet reads **zero external/untrusted emails or web pages** (Leg 2 dropped).
2. **Dynamic session tainting (`K13`, practiced in `Lab L04`):**
   - One interactive assistant supports both *"summarize my inbox"* and *"email my weekly notes"* — just **not combined blindly in one tainted session**:
   - In compact single-task labs (`Lab L04`), reading `UNTRUSTED` input (`saw_untrusted = True`) + `PRIVATE` secrets (`saw_secret = True`) locks external egress monotonically for the session. **In production multi-turn apps (`K13`, `K14`, `S01`)**, avoid frustrating over-taint lockouts after the first external email by isolating taint **per sub-task or thread worker** (resetting in a clean sub-agent context at explicit user-initiated task boundaries), downgrading tainted writes to **staging drafts** or **allowlisted internal links** (`K18`), or requiring explicit **content-bound human declassification (`D06`)** rather than permanent boolean session freezes.
3. **Human-in-the-Loop circuit breaker (`D06`):**
   - If a workflow truly needs all three (e.g., drafting an external reply from private notes triggered by an external email), transition to **explicit content-bound human review** (or draft-only mode) before dispatching the external call.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Silent exfiltration via indirect prompt injection (`A02`, `A05`), including `EchoLeak` (`B01`), `GitHub MCP` (`B02`), `Supabase MCP` (`B04`), and `ForcedLeak` (`B11`) | Covert leakage if a client UI renders active Markdown images/links (`K21`) on an agent you *thought* had no egress tool! |
| Cross-turn poisoning buildup (`T04`) inside long multi-turn chats when stateful session tainting (`K13`) tracks every source touched | Damage limited purely to **2 legs**: e.g., an agent with `Private + Egress` (no untrusted input) can still suffer non-adversarial bugs (`B08`) |

## Costs & trade-offs

- **Multi-step workflows feel two-step instead of magical 1-click:** Splitting an autonomous "read stranger's email → inspect private DB → reply immediately" loop requires an extra user click or session split (`Lab L04`). For security-critical workflows, that visible seam is a feature, not a bug.
- **Hidden egress vigilance:** Builders must audit Markdown image renderers, DNS lookups, link previews, and shared support-thread comments so Leg 3 doesn't sneak back in invisibly (`A05`).

## Where it comes from

- **Lethal Trifecta:** Simon Willison, *"The lethal trifecta for AI agents: private data, untrusted content, and external communication"*, Jun 16, 2025 (`https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/`).
- **Agents Rule of Two:** Meta AI (shared by Mick Ayzenberg), *"Agents Rule of Two: A Practical Approach to AI Agent Security"*, Oct 31, 2025 (`https://ai.meta.com/blog/practical-ai-agent-security/`).

## Related techniques

- [T04 · The lethal trifecta & the agents rule of two](../../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)
- [K13 · Taint tracking & session labels](../techniques/K13-taint-tracking.md) · [K21 · Output encoding & safe rendering](../techniques/K21-safe-rendering.md)
- [Lab L04 · The lethal trifecta email agent](../../labs/L04-lethal-trifecta/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D03 · Capability & information-flow-based agents](D03-capability-ifc-agents.md) · [📚 Part 7A](README.md) · [Next: D05 · Least-privilege tool design ➡](D05-least-privilege-tool-design.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
