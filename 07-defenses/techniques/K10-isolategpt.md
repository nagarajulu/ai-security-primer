<!-- asp:meta id=K10 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# IsolateGPT — hub-and-spoke isolation

> **ASP-K10** · 🔴 301 · Family: isolation · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

When one general AI assistant connects to ten third-party plugins, apps, or sub-agents inside **one shared context window**, any single malicious plugin or untrusted spoke contaminates the entire brain (`B03` cross-server shadowing, `P08`). **IsolateGPT** introduces a classic **hub-and-spoke execution isolation architecture**: each third-party app/spoke runs inside its own isolated execution environment (`spoke`), communicating strictly through a central **Hub** that enforces collaboration rules and user confirmations before cross-spoke actions happen.

## The picture

```mermaid
flowchart TB
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    User["🟩 User"]:::trusted --> Hub["🟨 Central IsolateGPT Hub<br/>Mediates routing & approvals"]:::control
    Hub --> S1["⬜ Spoke A (Code / Files App)<br/>Isolated context window"]:::trusted
    Hub --> S2["🟥 Spoke B (External Web App)<br/>Isolated context window"]:::untrusted
    Hub --> S3["⬜ Spoke C (Email / Mailer App)<br/>Isolated context window"]:::trusted
    S2 -. "Direct access to Spoke A/C BLOCKED!" .-> S1
    linkStyle 4 stroke:#cf222e,stroke-width:2px
```

Placing each app or external agent in an isolated spoke prevents untrusted instructions inside Spoke B from directly inspecting or invoking tools inside Spoke A or Spoke C without Hub mediation.

## How it works

### Hub-and-spoke architecture (`NDSS 2025`, `arXiv:2403.04960`)

1. **System App (`Hub`):** Routes user requests, maintains global execution isolation guarantees, and never grants third-party spokes unconstrained raw context sharing.
2. **Isolated App Spokes (`Execution Environments`):** Each untrusted/third-party extension or plugin executes strictly with its own scoped memory and context — unable to poison global instructions or silently call sibling extensions directly (`A08` cross-app shadowing).
3. **Mediated Cross-App Transitions:** Whenever one spoke genuinely needs output from or action by another app (`Spoke B` wants `Spoke C` to send email), the **Hub** intercepts the unexpected cross-boundary jump and enforces explicit **policy or user confirmation** before bridging execution (`A18`, `D11`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Unmediated **cross-app / cross-server contamination** (`A08`, `B03` cross-server shadowing, `A18` lateral jumps) inside hub-and-spoke multi-app platforms | Compromise strictly **within** a single over-privileged spoke that already holds wide internal capabilities and open egress (`T04`) |
| Silent inter-app background hijacks between isolated extensions (`A18`) | Approval fatigue if users blindly approve Hub cross-app prompts without inspecting data provenance (`F21`, `D06`) |

## Costs & trade-offs

- **Token & latency overhead from context duplication:** Running isolated spoke LLM instances per app consumes extra context tokens and handoff overhead compared to stuffing every extension into one flat prompt.
- **Role in multi-agent systems (`P08`, `D11`):** Provides the core mental blueprint for separating untrusted third-party MCP servers and sub-agents via distinct context boundaries instead of shared global memory.

## Where it comes from

- **Primary paper:** Yuhao Wu, Franziska Roesner, Tadayoshi Kohno, Ning Zhang, Umar Iqbal (WashU / UW), *"IsolateGPT: An Execution Isolation Architecture for LLM-Based Agentic Systems"*, **NDSS 2025**, `arXiv:2403.04960` (`v1` originally titled *"SecGPT: An Execution Isolation Architecture for LLM-Based Systems"*), `https://arxiv.org/abs/2403.04960`.

## Related techniques

- [P08 · Multi-agent systems & A2A](../../02-how-ai-and-agents-work/P08-multi-agent-and-a2a.md) · [D11 · Multi-agent security](../patterns/D11-multi-agent-security.md)
- [A08 · Tool poisoning, shadowing & rug pulls](../../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md) · [A18 · Inter-agent trust](../../04-attack-classes/A18-inter-agent-trust/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K09 · Progent — programmable privilege control](K09-progent.md) · [📚 Part 7B](README.md) · [Next: K11 · MELON — masked re-execution ➡](K11-melon.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
