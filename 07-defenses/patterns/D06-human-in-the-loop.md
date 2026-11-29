<!-- asp:meta id=D06 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Human-in-the-loop that works

> **ASP-D06** · 🟡 201 · Family: human factors · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Saying *"we ask the user before running tools"* usually fails in practice: prompting on routine reads causes **approval fatigue** (`F21`), while showing confusing raw JSON or truncated markdown lets attackers disguise malicious parameters (**UI deception**, `B03`). **Human-in-the-Loop (HITL) that works** keeps prompts **rare** (high-risk sinks only), **legible** (clear unified diffs and exact destinations), and **tamper-bound** (the exact approved arguments execute unchanged, `F11`).

## The picture

```mermaid
flowchart TB
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    Call["🧠 Agent Proposes Action"] --> Tier{"🟨 Deterministic Risk Tiering"}
    Tier -->|"Low risk & sandboxed<br/>(read docs · grep · math)"| Auto["🟩 Auto-Allow Silently<br/>(zero fatigue!)"]:::trusted
    Tier -->|"Config · Prod · Auth ·<br/>Shell outside sandbox"| Gate["🟨 Content-Bound HITL Dialog<br/>1 · Plain diff + exact target host<br/>2 · Highlight UNTRUSTED taint<br/>3 · Bind signature to canonical args"]:::control
    Gate -->|"User clicks Approve"| Exec["🟩 Execute Exact Approved Hash Only"]:::trusted
    Gate -->|"Cancel / mismatch"| Deny["🛡️ Abort Action"]:::untrusted
    linkStyle 1,3 stroke:#1a7f37,stroke-width:2px
```

Auto-allowing genuinely safe sandboxed reads eliminates modal spam so human reviewers only pause when crossing irreversible, privileged, or cross-origin boundaries — seeing immutable diffs and provenance indicators.

## How it works

### Four engineering rules for trustworthy HITL (`F11`, `F21`)

1. **Risk-tier aggressively (never prompt on reads inside safe scopes):** Keep modals reserved for **irreversible mutations**, **outbound egress during tainted runs**, **protected config edits (`B05`)**, and **credential/billing actions** so humans actually read them.
2. **Display exact canonical facts, not model-written summaries:** Never let the untrusted LLM author the confirmation dialog title or hide fields beneath `"Show parameters"` folds (`WhatsApp MCP` confirmation hiding, `B03`). Render the resolved filesystem path, exact recipient/domain, SQL verb, or full unified diff deterministically from tool parameters.
3. **Surface provenance / taint status visibly:** If untrusted web pages, external emails, or third-party MCP `tools/list` metadata entered the current session (`K13`), highlight a visible caution banner (*"Session read external content from `issue#42`"*).
4. **Bind approval to a canonical digest + scope lease (`F11`, `K16`):** Clicking `"Allow"` once for `read_file("README.md")` must never grant blank future approval across `.cursor/mcp.json` (`MCPoison`, `CVE-2025-54136`), nor permit arguments to change between prompt display and execution (`TOCTOU`). Never expose an LLM argument to disable HITL (`CVE-2026-18733`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Silent zero-click attacks across destructive writes, outbound transfers, or config tampering (`B01`, `B05`, `B08`) | Social-engineered humans (`ASI09` / `A20`) who knowingly approve a convincing deceptive action shown in UI (`F21`) |
| Modal-bypass parameter hiding (`B03`) & stale shared-config approvals (`CVE-2025-54136`) | Long latency gaps during unattended batch/CI runs where no human is online to respond (use `D04` / sandboxes instead) |

## Costs & trade-offs

- **Friction vs. unattended automation:** Truly autonomous background agents (`CI` / webhook bots) have no human sitting at a keyboard — forcing interactive HITL breaks unattended loops, whereas removing Trifecta legs (`D04`) and sandboxing (`K17`) secures them without human blocking.
- **Approval fatigue & latency budgets:** Bombarding users with confirmation modals for low-risk actions trains them to click "Approve" reflexively (**rubber-stamping**). Keep HITL exclusive to high-impact/tainted state transitions: auto-allow read-only calls, downgrade medium-risk writes to reversible **staging drafts** (`create draft / open PR`), require **step-up re-authentication** (`FIDO2/WebAuthn` or OTP) for Tier-3 irreversible actions (fund transfers, IAM grants, production deletes), and **fail closed on approval timeout** (never auto-approve after an SLA timer expires).
- **Segregation of Duties (SoD) & async state-precondition checks:** A single user clicking "Approve" for their own self-requested Tier-3 action (`IAM role grant, prod migration, large payout`) provides zero dual-control — require an **independent reviewer (`requester != approver`)** under enterprise SoD rules (`S03`, `D12`). For asynchronous approvals (`Slack`/`Teams`/`email` minutes later), re-verify **state preconditions and parameter hashes (`time-of-check to time-of-use`)** right before execution so a file diff, recipient, account balance, or permission scope cannot drift between modal display and actual dispatch.
- **UX engineering investment:** Rendering clean diffs, domain badges, and provenance indicators takes real UI work compared to printing a raw JSON dump modal.

## Where it comes from

- **Classic origin:** Reference monitor binding (`F11`, Anderson 1972) and usable security warnings against habituation / alert fatigue (`F21`).
- **Agentic specification & risk mapping:** OWASP `ASI09` (*Human-Agent Trust Exploitation*), `MCP Specification (2025-03-26)` human-in-the-loop guidance on sampling & tool execution, and Invariant Labs (*WhatsApp MCP Exploited*, Apr 2025).

## Related techniques

- [F21 · Human factors & social engineering](../../01-security-fundamentals/F21-human-factors.md)
- [A20 · Human–agent trust exploitation](../../04-attack-classes/A20-human-agent-trust/README.md) · [B03 · Tool poisoning & confirmation hiding](../../06-breach-anatomies/B03-mcp-tool-poisoning.md)
- [D04 · Rule of Two](D04-breaking-the-trifecta.md) · [K16 · Tool-definition pinning](../techniques/K16-tool-definition-pinning.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D05 · Least-privilege tool design](D05-least-privilege-tool-design.md) · [📚 Part 7A](README.md) · [Next: D07 · Securing MCP ➡](D07-securing-mcp.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
