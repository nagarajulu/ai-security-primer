<!-- asp:meta id=D11 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# Multi-agent security

> **ASP-D11** · 🔴 301 · Family: isolation & information flow · Maturity: 🔧 emerging · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Whenever Agent A calls Agent B, Agent B starts a fresh context window — and unless you deliberately propagate trust labels and attenuate credentials across that handoff, Agent B becomes an instant confused deputy (`F10`, `A18`, `B18`).** Securing multi-agent topologies requires three laws across every hop: **monotonic taint inheritance (tainted parent always creates tainted child)**, **attenuated capability delegation**, and **authenticated, typed inter-agent contracts**.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Ag1["🤖 Agent A (Researcher)<br/>taint={UNTRUSTED}"]:::untrusted -->|"delegate(typed_req, scope)"| Hub["🟨 Orchestration Bus / Security Hub:<br/>1 · Sign & Auth Caller Agent (mTLS)<br/>2 · child.taint |= parent.taint (L12)<br/>3 · Scope <= Allowed_Minimal_Tools<br/>4 · Isolate Execution (K10)"]:::control
    Hub -->|"If parent UNTRUSTED & sink/private asked"| Deny["🛑 Escalation Blocked"]:::trusted
    Hub -->|"Clean caller + valid narrow scope"| Ag2["🟩 Sub-Agent B (Scoped Worker)<br/>only cache:rotate enabled"]:::trusted
```

Look how this contrasts with naive `A2A` / multi-agent chains: the orchestration bus treats **every inter-agent message as potentially injected (`I = MIN(sender_integrity, channel_integrity)`)** rather than upgrading low-trust data just because a fellow bot forwarded it.

## How it works

1. **Propagate taint monotonically across delegation (`K13`, `Lab L12`):** Never give sub-agents clean `SessionState` amnesia. Before spawning a sub-agent or sending a peer request, merge `parent.labels` into `child.inherited_labels` (`effective = child_labels | inherited_labels`), and **deny delegating privileged operations directly from `UNTRUSTED` turns**.
2. **Require scope attenuation & narrow capability allowlists (`D10`, `Lab L12`):** Enforce `SCOPE_TOOLS` inside the sub-agent's own policy enforcement point (`ops_agent` refuses `read_deploy_secret` and `run_ops_webhook` when granted `scope="cache:rotate"`) so compromise of either the orchestrator or the message transport cannot invoke extra tools.
3. **Authenticate & pin agent-to-agent discovery cards (`P08`, `K16`):** Require signed discovery manifests (`Agent Cards`) verified by an enterprise registry before orchestrators recruit peers — blocking poisoned discovery descriptions (`B18`).
4. **Use typed schemas & hub isolation instead of shared free-text prompts (`IsolateGPT`, [`K10`](../techniques/K10-isolategpt.md)):** Isolate separate spokes/agents without shared mutable state, cap delegation fan-out/depth (`K23`), and require structured JSON schemas across messages with `Spotlighting` (`K01`) on embedded prose.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Low-trust worker agents coercing privileged sub-agents into secret leaks or admin webhooks (`A18`, `B18`, `L12`) | Malicious logic *inside a fully trusted, untainted orchestrator* if an internal privileged developer deliberately invokes admin actions directly |
| Cross-agent worm propagation (`Morris II`) & unauthenticated peer impersonation (`ASI07`) | Subtle task hallucinations between peer agents when both hold valid clean permissions (requires semantic verification / evals [`K29`](../techniques/K29-red-teaming-evals.md)) |

## Costs & trade-offs

- **Orchestration overhead:** Enforcing STS token exchanges (`K20`), mTLS identities, and strict typed message contracts between every pair of micro-agents adds latency and schema design work over free-form "agents chatting in Markdown".
- **Reduced flexibility of dynamic agent discovery:** Restricting recruitment to signed, vetted registries limits open plug-and-play swarms while eliminating supply-chain & second-order discovery injection (`B18`).

## Where it comes from

- **Research & architectures:** **IsolateGPT** (`Wu et al., arXiv:2403.04960`, NDSS 2025), AppOmni ServiceNow Now Assist second-order discovery injection (`Nov 2025`, `B18`), `Morris II` (`arXiv:2403.02817`), and OWASP `ASI07` / `ASI08`.

## Related techniques

- [P08 · Multi-agent systems & A2A](../../02-how-ai-and-agents-work/P08-multi-agent-and-a2a.md) · [A18 · Inter-agent trust & cascading failures](../../04-attack-classes/A18-inter-agent-trust/README.md) · [B18 · Second-order inter-agent injection](../../06-breach-anatomies/B18-second-order-inter-agent.md)
- [K10 · IsolateGPT](../techniques/K10-isolategpt.md) · [K13 · Taint tracking](../techniques/K13-taint-tracking.md) · [S09 · Multi-agent swarm design](../../08-system-design/S09-multi-agent-swarm.md)
- **Break-and-Fix lab:** [L12 · Confused-deputy sub-agent](../../labs/L12-confused-deputy-subagent/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D10 · Agent identity & authorization](D10-agent-identity.md) · [📚 Part 7A](README.md) · [Next: K01 · Spotlighting (delimiting, datamarking, encoding) ➡](../techniques/K01-spotlighting.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
