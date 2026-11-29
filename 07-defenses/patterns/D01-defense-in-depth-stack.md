<!-- asp:meta id=D01 level=101 status=reviewed last_reviewed=2026-11 template=technique -->
# The defense-in-depth stack for AI systems

> **ASP-D01** · 🟢 101 · Family: architecture · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Because **no single guardrail around an LLM stops every attack** (`T02`), secure AI systems are built like an onion: inner probabilistic layers (model alignment, prompt spotlighting, classifier triage) reduce routine mistakes, while **outer deterministic engineering layers** (harness taint rules, argument guards, scoped OAuth tokens, OS sandboxes, egress allowlists, human diff checks, and telemetry) ensure a successful prompt injection still cannot steal secrets or trigger damage.

## The picture

```mermaid
flowchart TB
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    L1["1–2 · Model & Input Formatting<br/>Alignment · Spotlighting · Canonicalization"]:::neutral --> L2["3 · Runtime Harness / IFC<br/>Rule of Two · Dual LLM · CaMeL · Taint"]:::control
    L2 --> L3["4 · Tool Boundary & Arg Guards<br/>Policy Engine · Paths · SQL AST · Schema Pins"]:::control
    L3 --> L4["5 · Identity & Scoped Secrets<br/>Secret Broker · Short-Lived OAuth Tokens"]:::control
    L4 --> L5["6 · Sandbox & Network Egress<br/>MicroVM · Deny-by-Default IP & UI Rendering"]:::trusted
    L5 --> L6["7–8 · HITL & Observability / IR<br/>Diff Approval · Canary Tokens · Kill Switch"]:::trusted
    linkStyle 0,1,2,3,4 stroke:#1a7f37,stroke-width:2px
```

Probabilistic model-level controls sit inside layers 1–2 as speed bumps, while layers 3–8 enforce deterministic containment, least-privilege identity, human diff gates, and telemetry outside the model before secrets, networks, or irreversible actions are touched.

## How it works

### Eight defense-in-depth layers mapped to concrete controls

| Layer | Security property | Deterministic or probabilistic? | Concrete controls in Part 7B |
|---|---|---|---|
| **1 · Model training** | Prioritizes system instructions over untrusted data | Probabilistic (`T02`) | `K02` Instruction Hierarchy, `K03` StruQ / SecAlign |
| **2 · Prompt & input formatting** | Marks untrusted inputs; strips hidden bytes | Mixed (`K22` deterministic) | `K01` Spotlighting, `K22` Invisible-char canonicalization |
| **3 · Runtime harness / IFC** | Breaks Lethal Trifecta & propagates taint | **Deterministic** | `D04` Rule of Two, `K06` Dual LLM, `K07` CaMeL, `K08` FIDES, `K13` Session taint |
| **4 · Tool boundary & schema** | Validates arguments, SQL/shell ASTs, pinned schemas | **Deterministic** | `K09` Progent, `K14` Policy engines, `K15` Arg guards, `K16` Hash pinning |
| **5 · Identity & secrets** | Keeps raw keys out of context; narrows audience scopes | **Deterministic** | `K19` Secret brokering, `K20` OAuth/RFC 8707/RFC 8693 |
| **6 · Sandbox & network egress** | Confines OS/filesystem execution & outbound HTTP/UI links | **Deterministic** | `K17` Sandboxes (`Landlock`/`gVisor`/`microVMs`), `K18` Egress allowlists, `K21` Safe rendering |
| **7 · Human-in-the-loop** | Requires rare, readable, content-bound diff approval | Human (`D06`) | `D06` Risk-tiered diff modals (zero approval fatigue) |
| **8 · Observability & IR** | Detects escapes rapidly & fires kill switches | **Deterministic alerts** | `K24` Canary tokens, `K30` Trace logs, `D13` Incident playbooks |

### Core engineering rule

Always design **from the outside in**: build layers 3–6 first so that if layers 1–2 fail 100% against a zero-day jailbreak, **no unauthorized action or secret leak occurs**. For **long-horizon async agents**, **extended-reasoning models**, and **GUI computer-use agents**, layers 5–8 become mandatory backstops: cap reasoning/step budgets (`K23`), bind short-lived async delegations (`D10`), and isolate OS/browser windows (`K17`, `S06`) rather than trusting pixel-click heuristics alone.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Single-point failures (e.g., prompt jailbreak bypasses classifier → stopped by session taint, arg guard, and egress proxy) | Uncontrolled excessive permissions intentionally granted directly to untrusted flows (`B04` if `service_role` + open egress coexist intentionally) |
| Classic CWE exploitation inside MCP tool wrappers alongside indirect injection (`B16`) | Unbounded business-logic risk if legitimate human operators repeatedly approve deceptive actions without inspection (`F21`) |

## Costs & trade-offs

- **Engineering effort:** Concentrating first on layers 3–6 (capability/taint gates, read-only DB roles, sandboxed containers, CSP/render hygiene) gives dramatically higher security return per hour than endlessly tuning classifier thresholds at layer 1.
- **Latency & token cost trade-offs:** Prefer sub-millisecond deterministic checks wherever possible, reserving extra model calls or cold-started microVMs for high-risk untrusted paths (`D02`).

### Sequencing controls from MVP to high assurance

Start with lightweight deterministic harness checks (**Days 1–7:** argument schemas, URL/Markdown sanitizers, step/budget caps, and sandboxes for code execution) before adding heavier multi-user gateway auth or specialized research isolation (`K07 CaMeL`, `K08 FIDES`) when untrusted-to-sink paths cannot be separated cleanly (`D04`).

<details><summary><b>🟡 201 Go deeper: Order-of-magnitude latency, effort &amp; cost budget across Layers 1–8</b></summary>

Sequence hardening pragmatically (**Week-1 MVP -> GA Multi-User -> Regulated/High-Autonomy**): ship `[S]` deterministic harness gates (`K13`–`K15`, `K21`, `K23`) first and leverage your [Build-vs-Buy Shared Responsibility Matrix](../operating/D16-standards-map.md) before investing in **`[Research ref]` IFC interpreters (`CaMeL` / `FIDES`)** only when untrusted-to-sink dataflows cannot otherwise be decoupled (`D04`):

| Mechanism / Layer | Build effort (`App` vs `Platform`) | Typical p95 latency overhead | Extra LLM token / compute cost | When justified |
|---|---|---|---|---|
| **Policy PEP, taint state, arg AST, budgets (`K13`–`K15`, `K23`)** | **`S` (`hours`, `[App]`)** | `< 1 ms` in-process (`~1–5 ms` remote OPA/Cedar) | `0` extra tokens | **Always on (Day-1 `[P0]`)** across every tool/resource turn |
| **Safe rendering, CSP & Unicode strip (`K21`, `K22`)** | **`S` (`hours`, `[App]`)** | `< 1 ms` | `0` extra tokens | **Always on (Day-1 `[P0]`)** on chat/IDE outputs & untrusted text |
| **Input encoder classifier (`K04` `Prompt Guard 2`)** | **`S–M` (`days`, `[Platform]`)** | `~10–50 ms` per chunk (`512`-tok sliding windows) | Low GPU/CPU inference | Triage & SIEM telemetry on external ingress (`not authz`) |
| **Scoped `RFC 8707`/`8693` OAuth, broker & gateway (`S08`, `K19`, `K20`)** | **`L` (`multi-week`, `[Platform]`)** | `~5–20 ms` (`cached OBO`) | `0` extra tokens | **Multi-user GA / Enterprise (`consume shared S08 gateway`)** |
| **OS/VM Sandboxing & egress proxy (`K17`, `K18`)** | **`M–L` (`days–weeks`, `[Platform]`)** | `< 5 ms` `Landlock`/`Seatbelt`; `~100–300 ms` Firecracker cold start (`~10–30 ms` warm container) | Isolation VM RAM/CPU | **Always on (Day-1 `[P0]`)** for code exec, browser, or untrusted MCP |
| **Secondary LLM defense (`K06`, `K11`, `K12`) or `CaMeL`/`FIDES`** | **`M–L` (`days–weeks`, `[Research ref]`/`[Emerging]`)** | `~200–1,500 ms` per guarded turn | `~1×` extra call per chunk (`Map-Reduce` per chunk; `MELON` ~`2×` re-execution turns) | **Regulated / High-Assurance only** when Rule-of-Two (`D04`) alone blocks UX |
| **CI adversarial eval harness (`K29`)** | **`S–M` (`days`, `[App] + [Platform]`)** | `< 90s` PR gate (`~1–10 min` nightly) | `N = 20–100` nightly trials | Every prompt, schema, RAG ACL, or model/LoRA bump (`D12`) |

</details>

## Where it comes from

- **Classic origin:** Saltzer & Schroeder (*The Protection of Information in Computer Systems*, 1975, `doi:10.1109/PROC.1975.9939`) and traditional layered defense-in-depth (`F06`).
- **Modern agent synthesis:** OWASP GenAI Security Project (*OWASP Top 10 for LLM Apps 2025*, *Agentic Top 10 for 2026*), Meta AI (*Agents Rule of Two*, Oct 2025), and Beurer-Kellner et al. (*Design Patterns for Securing LLM Agents*, `arXiv:2506.08837`).

## Related techniques

- [D02 · Design patterns for injection-resistant agents](D02-injection-resistant-patterns.md)
- [D04 · Breaking the trifecta & applying the rule of two](D04-breaking-the-trifecta.md)
- [T02 · A model is not a security boundary](../../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md) · [Techniques catalog (`K01`–`K30`)](../techniques/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B18 · Second-order injection between enterprise agents](../../06-breach-anatomies/B18-second-order-inter-agent.md) · [📚 Part 7A](README.md) · [Next: D02 · Design patterns for injection-resistant agents ➡](D02-injection-resistant-patterns.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
