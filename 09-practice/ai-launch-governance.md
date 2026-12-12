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

    PR["⚙️ System Change / Vendor Intake"] --> Gate["🟨 Governance Templates:<br/>1 · TPRM Intake (models · SaaS · MCP)<br/>2 · Launch Readiness (Alpha / Beta / GA)<br/>3 · Time-Bounded Waiver (<= 90d expiry)"]:::control
    Gate -->|"All gates passed or capped waiver approved"| Go["🟩 Go / Conditional Go (K30 Telemetry Active)"]:::trusted
    Gate -->|"Open P0 gap · no waiver"| Stop["🛑 No-Go Hold (D12 Stage 5)"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Keep governance lightweight for low-risk Tier-1 iterations (`D12`) while enforcing verifiable exit evidence whenever production data, customer commitments, or third-party AI vendors cross trust boundaries.

## 1 · AI Launch Readiness Review (`LRR`) & Go/No-Go Sign-Off

Pair [`D12`'s 4-Tier Risk Matrix](../07-defenses/operating/D12-secure-ai-sdlc.md) and `[P0]`/`[P1]`/`[P2]` controls from [`X01`](agent-builder-checklist.md) with explicit rollout stage gates (`D12` Stage 5):

| Rollout stage | Permitted data / blast radius | Mandatory checklist gates (`X01`) | Quantitative exit criteria (`K29`, `D13`) | Required approvers *(Product/TPM drives LRR)* |
|---|---|---|---|---|
| **Internal Alpha** (`sandboxed employees`) | Synthetic/public docs OR scoped single-tenant **Private-Data PoC** (`S00`, `ZDR` live) | **100% of applicable non-waivable `[P0]`** gates in CI; unready features/connectors disabled | `0%` deterministic policy/unit failures (`labkit`/AST/SSRF); kill switch verified (`D13`) | Tech Lead (`EM`) + `AppSec` |
| **Limited Beta** (`opt-in customer cohort`) | Scoped production reads or draft-only writes; tight dollar/rate caps | All **`[P0]`** + **`[P1]`** hardening (`ZDR`/residency/DPA/TPRM, `D08`, `K16`) | Nightly `N >= 20` eval ASR `<= 5%` (`0%` deterministic); **Customer Gold Dataset (`>= 100` shadow queries: groundedness, FP refusal, real-IdP ACL parity, P95 latency & `$/query` SLO)**; kill-switch drill logged | `EM` + Product Lead + `AppSec` + `Privacy/Legal` *(if ZDR/PII)* |
| **Enterprise GA** (`Tier 3–4 / regulated`) | Full multi-tenant or regulated verticals (`S04`, `S05`, `S08`, `S12`, `S13`) | All **`[P0]` + `[P1]` + applicable `[P2]`** controls (`RFC 8693/8707`, Tier-2 WORM vault) | **Zero `[P0]` gaps · zero expired waivers**; **`N >= 100` multi-seed GA eval (`0` det. failures, empirical ASR `<= 1%`, 95% Clopper-Pearson UB `<= 3.0%`)** + Customer Gold Dataset pass; SOC alerts live (`K30`) | `EM` + Product VP + `CISO/SecArch` + `Privacy/Legal` (+ `Platform` for `S08`) |

### Copy-pasteable LRR sign-off block

```markdown
## AI Launch Readiness Sign-Off — <System Name>
- **Target Stage & D12 Risk Tier:** [Internal Alpha | Limited Beta | Enterprise GA] · Tier [1 | 2 | 3 | 4]
- **Architecture & Change Materiality (`S00` / `D12`):** Signed DFD `<link>` | Trifecta disposition `<2-leg | Bounded 3-leg>`
- **Pinned Production Artifacts (`D14` / `K16`):** Model Checkpoint `<id + AI BOM SHA-256>` | Prompt Hash `<sha256>` | MCP `tools/list` Digest `<sha256>`
- **Checklist Verification (`X01`):** `[P0]` (non-waivable): [Pass: Y/N] | `[P1]`: [Pass | Deferred (Alpha) | Waived (<WAIVER-ID>)] | `[P2]`: [Pass | N/A | Waived (<ID>)]
- **Eval & Customer Gold Dataset (`K29`):** Run Date `<YYYY-MM-DD>` | CI Det. Gate `<0% fail>` | Live ASR `<X/N>` (`<= band`) | Gold Dataset (`>=100` shadow queries): Groundedness `<%>` | ACL Parity `<Pass>` | P95 Latency / `$/query` `<SLO>`
- **Operational Readiness (`D13` / `K30`):** Kill-Switch Owner `<Platform/SRE + SecOps>` | Degradation Tier `<A/B/C>` | `K24` Canary `<Active>` | Staging Drill `<YYYY-MM-DD>` | SIEM Alerts `<link>`
- **Legal, Residency & EU AI Act (`D15` / `D16`):** Topology `<T1-SaaS | T2-VPC | T3-BYOC | T4-OnPrem>` | ZDR/Residency `<Verified>` | EU AI Act Role `<Deployer | Provider (Art. 25)>` · Tier `<Minimal | Art. 50 | Annex III | Annex I>` · Prohibited Screen `<Pass>` | Sector Tags `<None | GDPR DPIA | HIPAA | PCI-DSS | SOX | GLBA/SR 11-7>`
- **Open Bounded Waivers (`ASP-X07 §2`):** `<None | WAIVER-ID + expiry (0 expired allowed)>`
- **Disposition:** **[ GO | CONDITIONAL GO (conditions + due date) | NO-GO ]**
- **Approvers (`Name · Role · Date`):**
  - *Alpha:* `EM/Tech Lead` | `AppSec`
  - *Beta/GA:* `EM` | `Product Lead/VP` | `CISO/AppSec` | `Privacy/Legal` | `Platform (if S08)` · *(Driven by Product/TPM)*
```

## 2 · Security Exception & Rule-of-Two Waiver Template

Core **`[P0]` Day-1 Must-Ship gates (`secrets out of prompts/env, SSRF/path/SQL guards, no service_role, localhost auth, sandbox egress, kill switch`) are strictly NON-WAIVABLE at any stage.** Time-bounded waivers cover only: (a) a **`Rule-of-Two Leg-3 Waiver` (`<= 30 days`)** where an intentional 3-leg workflow already meets `[P0]` via mandatory `HITL` + hard blast-radius caps (`Alpha/Beta only; GA extension requires CISO + VP Eng exception`), or (b) a **`[P1]`/`[P2]` Deferral Waiver (`<= 90 days`)**:

```markdown
## AI Security Exception Waiver — <WAIVER-YYYY-NNN>
- **Waiver Class & Control Deviated:** `[Rule-of-Two Leg-3 (<=30d) | P1/P2 Deferral (<=90d)]` — exact `[P1]/[P2]` item (`X01`)
- **Affected System & Scope:** Exact service, environment, Risk Tier, tenant cohort, and permitted tool list
- **Compensating Controls Active Today:** e.g., deterministic `[P0]` schema/SSRF guards + `$50/tx` hard cap + `create_draft` HITL
- **Hard Blast-Radius Ceiling:** Max dollars/hour, max records/session, max cohort size (`auto-halt if exceeded`)
- **Remediation Owner & Plan:** `<EM / Engineer>` · Ticket `<ENG-1234>` · Target architecture milestone
- **Hard Auto-Expiry & Max Renewals:** `<YYYY-MM-DD>` *(<=30d Leg-3 / <=90d P1-P2; **Max 1 renewal** — >180d requires CISO + VP Eng)*
- **Auto-Revocation Triggers:** Immediate revocation upon blast-cap breach OR any `SEV-1`/`SEV-2` security incident (`D13`)
- **Sign-Off:** `Business Risk Owner (EM / Product VP)` + `Security Approver (CISO / AppSec)` + `Privacy / Legal` *(Mandatory co-sign if data governance, ZDR, residency, ACLs, or EU AI Act/sector rules are touched)*
```

## 3 · Third-Party Model API, AI SaaS & Remote MCP Vendor Questionnaire (`TPRM`)

Match review rigor to blast radius cleanly across two intake tracks (`D14`):

- **Tier A Fast-Lane (`<= 5 business days`):** Pre-contracted paved-road LLM providers (`Bedrock`/`Vertex`/`Azure` existing enterprise DPAs) or vetted read-only MCP connectors adopting standard internal manifests with clean `SOC 2 Type II` + `AI BOM` already on file.
- **Tier B Full AI TPRM (`15–20 business days`):** Net-new commercial AI SaaS, external write-capable MCP connectors (`S07`), or regulated PII/PHI/CDE workloads. **Required Vendor Evidence Packet:** `SOC 2 Type II` (+ bridge letter if >90d), executed `DPA`/`BAA`, contractual `ZDR` addendum, `CAIQ / HECVAT / SIG`, and signed `AI BOM`.

| Domain | Required vendor disclosure & contractual check | Red flag / hold trigger | Cross-ref |
|---|---|---|---|
| **1 · ZDR & abuse retention** | Written **Zero Data Retention (`ZDR`)** addendum separating "no training" from zero prompt/response disk storage (`clarifying 14–30 day abuse-monitoring opt-outs and disabled Batch/Threads/Caching side effects`) | Vendor offers "training opt-out only" while keeping 30-day prompt logs | [D15](../07-defenses/operating/D15-data-governance.md) |
| **2 · Residency & intra-jurisdiction failover** | Contractual region pinning (`Bedrock PrivateLink` / `Vertex PSC` / `Azure VNet` + VPC Endpoint Policy pinning) restricting failover strictly to **approved intra-jurisdiction pairs** with matching ZDR/multi-region KMS | Cross-jurisdiction spillover spills EU/regulated PII to foreign GPUs | [D15](../07-defenses/operating/D15-data-governance.md) |
| **3 · Key custody & isolation** | Tenant isolation proof (`gateway-overwritten cache_salt`, dedicated prefill pools, zero cross-tenant semantic cache, `K17` VFIO/CC GPUs) and scoped **`BYOK`/`CMEK`** (`Topology 2 dedicated store or per-tenant DEKs + compaction`) | Shared global prefix cache or shared cluster KMS key blocking tenant revocation | [D15](../07-defenses/operating/D15-data-governance.md) |
| **4 · Subprocessor chain** | Complete subprocessor list covering **external embeddings, rerankers, moderation classifiers, eval harnesses, and tracing SaaS** | Subprocessor processes raw prompts outside primary DPA/ZDR/BAA | [D16](../07-defenses/operating/D16-standards-map.md) |
| **5 · `AI BOM` & model supply chain** | Signed **AI Bill of Materials (`AI BOM`)**, weight integrity (`safetensors` + Sigstore), dataset lineage, and advance notice on checkpoint swaps | Silent weight swaps without customer `K29` eval window (`D12`) | [D14](../07-defenses/operating/D14-ai-supply-chain-program.md) |
| **6 · Remote MCP & tool mutation** | Version pinning (`no @latest`), cryptographic `tools/list` schema change alerts (`S07`), strict `RFC 8707` `aud` support (`no passthrough`), and `elicitation`/sampling off | Remote MCP mutates schemas silently or demands raw token passthrough | [D07](../07-defenses/patterns/D07-securing-mcp.md), [S07](../08-system-design/S07-mcp-marketplace.md) |
| **7 · Incident & breach SLA** | Contractual notification SLA (`<= 24h` preliminary `SEV-1`, `<= 48–72h` regulated), trace correlation (`trace_id`), and connector shutoff | "Reasonable efforts" notice without binding hours or audit export | [D13](../07-defenses/operating/D13-detection-and-ir.md) |
| **8 · IP & output indemnity** | Third-party IP/copyright indemnification covering outputs, explicit ban on vendor secondary model reuse, and full customer IP ownership | Asymmetrical customer liability or unclear commercial ownership rights | [D16](../07-defenses/operating/D16-standards-map.md) |
| **9 · EU AI Act `GPAI` / `Art. 53`** | Chapter V `GPAI` `Art. 53` technical docs, EU copyright-compliance summary, `Art. 55` systemic-risk status, and `Art. 25` modification guardrails | Missing frontier-model disclosures blocking Annex III conformity | [D16](../07-defenses/operating/D16-standards-map.md) |
| **10 · Offboarding & purge SLA** | Termination deletion SLA (`<= 30 days`) + written **Certificate of Destruction** covering fine-tuned `LoRA` adapters, RAG indices, caches, & logs | Indefinite backup retention or residual customer-trained adapter weights | [D15](../07-defenses/operating/D15-data-governance.md) |
| **11 · PQC & crypto-agility** | Hybrid `X25519MLKEM768` TLS (`RFC 10024`) on API/PrivateLink endpoints, `AES-256` at-rest KMS (`CMEK`), and documented `ML-DSA` / hardware RoT roadmap before `2030` | Classical-only TLS on long-retention AI corpora or locked non-upgradable HSM/PKI roots | [F23](../01-security-fundamentals/F23-post-quantum-cryptography.md) |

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
