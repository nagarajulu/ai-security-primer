<!-- asp:meta id=X07 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# AI launch governance, waivers & vendor risk (TPRM)

> **ASP-X07** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Engineering checklists alone do not ship enterprise AI safely; repeatable governance requires three operational artifacts:** (1) a tiered **Launch Readiness Review (`LRR`) & Go/No-Go Sign-Off**, (2) a time-bounded **Security Exception & Rule-of-Two Waiver** with automatic expiry, and (3) a **Third-Party Model, AI SaaS & MCP Vendor Risk (`TPRM`) Questionnaire** catching zero-retention exceptions and hidden subprocessors before contracts sign.

## 🧠 Everyday analogy

A flight-readiness checklist tells mechanics which bolts to inspect (`X01`), whereas **dispatch sign-off**, **time-limited maintenance deferrals** ("fly only below 20,000 ft for 72 hours while Part B is backordered"), and **supplier airworthiness audits** are the governance paperwork keeping an airline accountable when deadlines press.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    PR["⚙️ System Change / Vendor Intake"] --> Gate{"🟨 Governance Templates:<br/>1 · TPRM Intake (models · SaaS · MCP)<br/>2 · Launch Readiness (Alpha / Beta / GA)<br/>3 · Time-Bounded Waiver (<= 90d expiry)"}:::control
    Gate -->|"All gates passed or capped waiver approved"| Go["🟩 Go / Conditional Go (K30 Telemetry Active)"]:::trusted
    Gate -->|"Open P0 gap · no waiver"| Stop["🛑 No-Go Hold (D12 Stage 5)"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Keep governance lightweight for low-risk Tier-1 iterations (`D12`) while enforcing verifiable exit evidence whenever production data, customer commitments, or third-party AI vendors cross trust boundaries.

## 1 · AI Launch Readiness Review (`LRR`) & Go/No-Go Sign-Off

Pair `[P0]`/`[P1]`/`[P2]` completion from [`X01`](agent-builder-checklist.md) with explicit rollout stage gates (`D12` Stage 5):

| Rollout stage | Permitted data / blast radius | Mandatory checklist gates (`X01`) | Quantitative exit criteria (`K29`, `D13`) | Required approvers |
|---|---|---|---|---|
| **Internal Alpha** (`sandboxed employees`) | Synthetic or public internal docs only; zero production PII/writes | All **`[P0]` Day-1 Must-Ship** controls verified in CI; single-tenant or sandboxed infra | `K29` deterministic policy unit tests pass (`100%` of known scenarios); kill switch verified (`D13`) | Tech Lead + AppSec Reviewer |
| **Limited Beta** (`opt-in customer cohort`) | Scoped production reads or draft-only writes; tight dollar/rate caps | All **`[P0]`** + **`[P1]`** hardening gates; ZDR/BAA/DPA live; pre-retrieval ACLs tested | Nightly `N >= 20` eval suite ASR within risk band; benign utility `>= baseline`; kill-switch MTTR drill logged | EM + Product Lead + AppSec + Privacy |
| **Enterprise GA** (`broad customer/regulated`) | Full production SLAs, regulated verticals (`S04`, `S05`, `S12`) | All **`[P0]` + `[P1]` + applicable `[P2]`** controls (`RFC 8693/8707`, immutable audit trail) | Zero open expired waivers; `K29` adaptive stress-test sign-off; SOC telemetry alerts live (`K30`) | EM + Product VP + CISO/SecArch + Privacy/Legal |

### Copy-pasteable LRR sign-off block

```markdown
## AI Launch Readiness Sign-Off — <System Name>
- **Target Stage:** [Internal Alpha | Limited Beta | Enterprise GA]
- **Architecture & Change Materiality (`S00` / `D12`):** Link to signed DFD + Trifecta posture
- **Checklist Verification (`X01`):** [P0 pass: Y/N] | [P1 pass: Y/N] | [P2 pass: Y/N | N/A]
- **Eval & Red-Team Evidence (`K29`):** CI deterministic gate `<link>` | Live-model ASR `<X/N>` | Utility `<Y%>`
- **Operational Readiness (`D13` / `K30`):** Kill-switch owner `<Team>` | Staging drill date `<YYYY-MM-DD>` | OTel SIEM alerts `<link>`
- **Legal / Data Governance (`D15` / `D16`):** Hosting topology `<Multi/VPC/BYOC>` | ZDR / Residency `<Verified>` | EU AI Act / Sector tier `<None | Limited | High-Risk>`
- **Open Exceptions (`ASP-X07 §2`):** `<None | WAIVER-ID + expiry>`
- **Disposition:** **[ GO | CONDITIONAL GO (conditions + due date) | NO-GO ]**
- **Approvers (`Name · Role · Date`):** Engineering | AppSec | Product/TPM | Privacy/Legal (if triggered)
```

## 2 · Security Exception & Rule-of-Two Waiver Template

When interim shipping needs temporary deferral of a `[P1]`/`[P2]` control or intentional three-leg Trifecta operation (`D04`, `S08`), document a bounded waiver — **never grant permanent unreviewed exceptions**:

```markdown
## AI Security Exception Waiver — <WAIVER-YYYY-NNN>
- **Control / Principle Deviated:** e.g., Rule-of-Two Leg 3 active (`T04`), interim OAuth token vault (`S08`), or `[P1]` manifest pin (`X01`)
- **Affected System & Scope:** Exact service, environment, tenant tier, and permitted tool list
- **Compensating Controls Active Today:** e.g., `$50/tx` hard backend cap + `create_draft` only + manual HITL review + egress allowlist
- **Hard Blast-Radius Ceiling:** Max dollars/hour, max records/session, max cohort size (`auto-halt if exceeded`)
- **Remediation Owner & Plan:** `<Engineer/EM>` · Ticket `<ENG-1234>` · Target architecture milestone
- **Hard Auto-Expiry Date (`<= 30 days P0-adjacent / <= 90 days P1-P2`):** `<YYYY-MM-DD>` *(Gateway blocks renewal unless re-approved)*
- **Dual Sign-Off:** Business Risk Owner (`EM / Product VP`) + Security Approver (`CISO / SecArch`)
```

## 3 · Third-Party Model API, AI SaaS & Remote MCP Vendor Questionnaire (`TPRM`)

Run this structured vendor assessment during `D14` intake and `D16` procurement before routing enterprise prompts or tools externally:

| Domain | Required vendor disclosure & contractual check | Red flag / hold trigger | Cross-ref |
|---|---|---|---|
| **1 · ZDR & abuse retention** | Written **Zero Data Retention (`ZDR`)** addendum separating "no training" from zero prompt/response disk storage (`clarifying 14–30 day abuse-monitoring opt-outs and whether Batch/Threads/Prompt Caching must stay disabled under ZDR`) | Vendor offers "training opt-out only" while keeping 30-day human/automated prompt logs | [D15](../07-defenses/operating/D15-data-governance.md) |
| **2 · Residency & spillover** | Contractual region pinning (`AWS Bedrock PrivateLink` / `Vertex PSC` / `Azure VNet`) with **cross-region failover/inference routing disabled** unless within approved boundary | Multi-region failover silently spills EU/regulated PII to US/foreign GPUs | [D15](../07-defenses/operating/D15-data-governance.md) |
| **3 · Key custody & isolation** | Proof of tenant partitioning (`separate KV-cache salt / dedicated prefill pools`, zero cross-tenant semantic cache, `K17` GPU isolation) and `BYOK`/`CMEK` crypto-shredding support for stored vectors/logs | Shared global prefix cache or inability to revoke tenant-specific encryption keys | [D15](../07-defenses/operating/D15-data-governance.md) |
| **4 · Subprocessor chain** | Complete subprocessor list including **third-party embeddings, rerankers, moderation classifiers, evaluation harnesses, and external observability SaaS** (`HECVAT` / `SIG`) | Subprocessor handles raw prompt/document text outside primary DPA/ZDR scope | [D16](../07-defenses/operating/D16-standards-map.md) |
| **5 · `AI BOM` & model supply chain** | Signed **AI Bill of Materials (`AI BOM`)**, weight integrity (`safetensors` + Sigstore), fine-tuning data provenance, and pre-notification window for base model checkpoint changes | Silent model weight swaps without changelog or customer eval window (`D12`) | [D14](../07-defenses/operating/D14-ai-supply-chain-program.md) |
| **6 · Remote MCP & tool mutation** | Version pinning guarantee (`no silent @latest pushes`), cryptographic `tools/list` schema change alerts (`S07`), strict `RFC 8707` `aud` support (no OAuth token passthrough, `D07`), and `elicitation`/sampling disabled by default | Remote MCP server mutates tool descriptions silently or demands raw user bearer passthrough | [D07](../07-defenses/patterns/D07-securing-mcp.md), [S07](../08-system-design/S07-mcp-marketplace.md) |
| **7 · Incident & breach SLA** | Contractual notification SLA (`<= 24h` preliminary, `<= 48–72h` regulated) plus trace-correlation support (`trace_id` log lookup) and emergency connector shutoff | "Reasonable efforts" notification without concrete hours or audit log exports | [D13](../07-defenses/operating/D13-detection-and-ir.md) |

## Common misconceptions

- **"Passing a third-party `SOC 2 Type II` report answers ZDR and KV-cache isolation."** → False. Legacy `SOC 2` audits rarely check LLM abuse-monitoring retention windows, prefix-cache cross-tenant isolation (`D15`), or cross-region GPU inference failover unless explicitly scoped.
- **"Security waivers just add red tape."** → False. Explicit time-bounded waivers let teams ship phased MVPs safely (`S00`) with hard blast caps while preventing temporary launch shortcuts from becoming permanent undocumented risk.

## ✅ Check yourself

<details><summary>Question 1: Why does `ASP-X07 §3` ask about abuse-monitoring retention separately from "do you train on our data?"</summary>

Many model vendors disable model training by default on commercial APIs yet retain prompts and completions for 14–30 days for trust-and-safety abuse review — violating healthcare/financial ZDR mandates unless a formal ZDR addendum disables or exempts retention (`D15`).

</details>

<details><summary>Question 2: What happens when a 30-day or 90-day security exception waiver expires?</summary>

The exception expires automatically rather than remaining grandfathered indefinitely: deployment/gateway gates require either completing the remediation ticket or securing explicit executive + security renewal with updated compensating controls.

</details>

<details><summary>Question 3: Which four controls distinguish a Beta LRR gate from Internal Alpha?</summary>

Beta introduces scoped production reads/drafts, requiring `[P1]` checklist items, contractual ZDR/residency/DPA controls verified, automated live-model `K29` eval thresholds passing nightly, and a tested `D13` kill switch.

</details>

## Further reading

- [D12 · Secure AI development lifecycle](../07-defenses/operating/D12-secure-ai-sdlc.md) · [D14 · AI supply-chain program](../07-defenses/operating/D14-ai-supply-chain-program.md) · [D16 · Standards & governance map](../07-defenses/operating/D16-standards-map.md)
- [X01 · Agent builder security checklist](agent-builder-checklist.md) · [S00 · Secure AI design review method](../08-system-design/S00-design-review-method.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X06 · Tools by defense layer](tools-by-defense-layer.md) · [📚 Part 9](README.md) · [Next: X08 · Team enablement, facilitation & competency guide ➡](team-enablement-guide.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
