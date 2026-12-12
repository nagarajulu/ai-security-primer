<!-- asp:meta id=D16 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Standards & governance map

> **ASP-D16** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Engineering teams often get buried under overlapping AI governance acronyms (`NIST AI RMF`, `AI 600-1`, `ISO/IEC 42001`, EU AI Act, `OWASP LLM/Agentic/MCP`, `MITRE ATLAS`, `Google SAIF`, `CoSAI`) without knowing which document solves which job.** Every major framework occupies one of four distinct roles: **management & legal governance (`ISO 42001`, EU AI Act)**, **risk-management lifecycle (`NIST AI RMF` + `AI 600-1`, `SAIF`)**, **threat & attack taxonomies (`OWASP Top 10`, `MITRE ATLAS`)**, and **shared supply-chain / ecosystem working standards (`CoSAI`, `OWASP AI Exchange`)**.

## 🧠 Everyday analogy

When building a commercial aircraft, **regulations (`FAA / EU AI Act`)** define legal obligations; **quality management standards (`ISO 9001 / 42001`)** prove your company follows repeatable processes; **hazard catalogs (`OWASP / MITRE ATLAS`)** list exact failure modes like bird strikes or wing icing; and **engineering checklists (`NIST AI 600-1 / ASP Part 9`)** tell mechanics what bolts to inspect before takeoff. Reading only the legal compliance sheet won't stop prompt injection.

## The picture

```mermaid
flowchart TB
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    subgraph Gov ["1 · Legal & Audit Governance"]
        EU["EU AI Act<br/>(binding EU risk tiers)"]:::control
        ISO["ISO/IEC 42001<br/>(certifiable AI MS)"]:::control
    end
    subgraph Risk ["2 · Risk Lifecycle & Security Architecture"]
        NIST["NIST AI RMF 1.0 + AI 600-1<br/>(Govern/Map/Measure/Manage)"]:::trusted
        SAIF["Google SAIF + CoSAI<br/>(practical AI security practices)"]:::trusted
    end
    subgraph Tech ["3 · Threat Catalogs & Technical Controls"]
        OW["OWASP LLM (2025) · Agentic (2026) ·<br/>MCP · AI Exchange"]:::control
        AT["MITRE ATLAS<br/>(adversary TTP matrix)"]:::control
    end
    Gov --> Risk --> Tech
```

## How the major frameworks compare

| Framework / Standard | Publisher | What it is for | Best time to reach for it |
|---|---|---|---|
| **NIST AI RMF 1.0 & NIST AI 600-1 (`GenAI Profile`)** | US NIST (`ai.gov`) | Risk-management lifecycle (**Govern, Map, Measure, Manage**) + concrete Generative AI risk actions (`confabulation`, `CBRN`, `data security`, `supply chain`) | Structuring org-wide AI risk programs and aligning security + privacy + reliability reviews (`D12`) |
| **ISO/IEC 42001** | ISO / IEC | First certifiable international **AI Management System (`AIMS`)** standard (PDCA governance, audits, controls) | Preparing enterprise customers, procurement security questionnaires, or third-party AI audits |
| **EU AI Act** | European Union | Binding **risk-tiered regulation** (Prohibited, High-Risk compliance duties, GPAI transparency/systemic risk, Limited-Risk disclosure) | Determining legal obligations, logging/human-oversight mandates, and high-risk system conformity in EU markets |
| **OWASP Top 10 for LLM Apps (`2025`)** | OWASP GenAI Project | App-layer risk taxonomy: `LLM01` Prompt Injection … `LLM10` Unbounded Consumption ([exact IDs](../../00-start-here/004-rosetta-stone-crosswalk.md)) | Training developers and scoping application threat models (`F05`, `A01`–`A21`) |
| **OWASP Top 10 for Agentic Apps (`2026`)** | OWASP GenAI Project (`Dec 2025`) | Agentic autonomy risks: `ASI01` Goal Hijack … `ASI10` Rogue Agents (tools, MCP supply chain, memory, inter-agent, human trust) | Designing, threatening-modeling, and reviewing tool-calling & multi-agent systems (`Part 8`) |
| **OWASP MCP Top 10 & AI Exchange** | OWASP | Protocol-specific MCP vulnerability list (`MCP01`–`MCP10`) + comprehensive cross-mapped AI security threat & control taxonomy | Auditing MCP deployments (`D07`, `S07`–`S08`) and detailed control traceability |
| **MITRE ATLAS** | MITRE | Adversarial Threat Landscape for AI Systems — ATT&CK-style **tactics & techniques matrix (`AML.T*`)** plus real case studies | Threat intelligence mapping, SOC detection rules (`D13`), and structured red-team reporting (`K29`) |
| **Google SAIF** (Secure AI Framework) & **CoSAI** | Google / OASIS CoSAI | Operational cloud/engineering framework (**SAIF**) + open multi-vendor working group specifications (**CoSAI** — supply chain, Defender playbooks) | Translating executive security principles into infrastructure, IAM, and supply-chain engineering teams |
| **NIST PQC (`FIPS 203–205`, `IR 8547`) & `CNSA 2.0`** | NIST / NSA | Post-quantum standards (`ML-KEM`, `ML-DSA`, `SLH-DSA`) + classical `RSA`/`ECC` deprecation (**after 2030**) and disallowance (**after 2035**) | Protecting long-retention AI corpora (`HNDL` hybrid TLS now) and gating PKI/signing rotation ([`F23`](../../01-security-fundamentals/F23-post-quantum-cryptography.md)) |

### Monday-Morning Enterprise Security Review Pack

When an enterprise customer or internal risk committee reviews an agent deployment, map your architecture and assurance evidence directly to the stakeholder packets they actually inspect:

| Stakeholder | Compliance / Assurance Frameworks | Monday-Morning Review Artifacts |
|---|---|---|
| **CISO / Security Architecture** | `SOC 2 Type II` + `ISO 27001` + `ISO/IEC 42001` | Signed Data-Flow Diagram (`S00`), Rule-of-Two disposition (`T04`), MCP gateway / egress architecture (`S08`), incident kill-switch runbook (`D13`), and quantitative KRIs (`below`) |
| **GRC / Third-Party Risk (`TPRM`)** | `HECVAT` / `SIG` / `AI BOM` (CoSAI) | Model & MCP server inventory (`D14`), completed **TPRM vendor questionnaire (`ASP-X07`)**, subprocessor list, tenant isolation matrix (`D15`), and immutable audit-log retention proof (`K30`) |
| **Privacy, Legal & Compliance** | `GDPR Art. 22/28` DPA · `HIPAA` BAA & Min-Necessary · `PCI-DSS` CDE · `ZDR` · `EU AI Act` | ZDR addendum, cross-tenant KV/cache & CDE segmentation proof (`D15`, `S05`, `S12`), `DPIA`/`FRIA`, PII redaction (`K28`), and `Art. 50` AI-transparency notices |
| **Product & Platform Engineering** | `SOC 2 Processing Integrity` · `SOX ITGC` · `NIST AI 600-1` · `OWASP ASI01–ASI10` | Completed `[P0]`/`[P1]` gates in [`ASP-X01`](../../09-practice/agent-builder-checklist.md), [`ASP-X07` LRR Sign-Off](../../09-practice/ai-launch-governance.md), CI eval pass (`K29`), and read-only/sandbox bounds (`K17`) |

### Build vs. Buy & Deployment Shared Responsibility Matrix

CISOs and engineering leaders run different **D01 Layer 1–8** controls depending on hosting model (`never assume vendor ZDR replaces customer IAM, RAG ACLs, or egress locks`):

| Responsibility / `D01` Layer | Enterprise SaaS AI & Commercial IDEs (`M365 Copilot`, `ChatGPT Ent.`, `Cursor`) | Managed Cloud Model APIs (`AWS Bedrock`, `GCP Vertex AI`, `Azure AI Foundry`, direct APIs) | Self-Hosted Open Weights (`vLLM`, `SGLang`, `TGI`, `LiteLLM` on K8s) |
|---|---|---|---|
| **Base model safety (`K02`–`K03`) & weights integrity (`K25`)** | **Vendor owns** (verify update notices & evals) | **Provider owns** (`customer owns fine-tune/LoRA evals, D12`) | **Customer Platform owns** (`safetensors`, Sigstore, Jinja2 sandbox, `A17`) |
| **Inference network, `ZDR` & `KV`/GPU isolation (`D15`, `K17`)** | **Vendor owns** (`verify ZDR + abuse-log contract`) | **Shared:** Provider isolates infra; **Customer enables** PrivateLink/PSC, regional pinning, & ZDR (`D15`) | **Customer Platform owns** (`K17` VFIO/CC GPUs, `cache_salt`, `vLLM` ZMQ mTLS, `A17`) |
| **RAG ACLs, tenant boundaries & `DLP` (`D08`, `D15`)** | **Shared:** Customer configures SaaS ACLs/labels (`Purview`); Vendor enforces connector | **Customer owns 100%** (pre-retrieval ACLs, vector partitioning, `RLS`, `K19` redaction) | **Customer owns 100%** |
| **Agent harness, tool PEP, `RFC 8707` OAuth & egress (`D04`, `D07`, `K14`–`K20`)** | **Shared:** Customer configures MDM workspace trust, approved MCP registry (`S08`), & proxy egress | **Customer owns 100%** (`host harness PEP, Rule-of-Two taint, scoped tokens, sandboxing`) | **Customer owns 100%** |
| **Observability, kill switches & `IR` (`D13`, `K30`)** | **Shared:** Vendor provides audit logs/tenant admin toggle; Customer ingests to SIEM & runs playbook | **Customer owns 100%** (Tier 1 redacted `OTel` spans + Tier 2 encrypted vault + gateway kill switch) | **Customer owns 100%** |

### EU AI Act (`2025–2028`) Milestones, Roles & Control Mappings

Key effective dates combine **`Regulation (EU) 2024/1689`** with **`Regulation (EU) 2026/1744` ("Digital Omnibus on AI", entered into force July 27, 2026)**:

| Milestone / effective date | Scope under `(EU) 2024/1689` + Omnibus `(EU) 2026/1744` | Engineering impact & primer control mapping |
|---|---|---|
| **Feb 2, 2025 (`in force`)** | **`Art. 4` AI Literacy** & **`Art. 5` Prohibited Practices** | Enforce acceptable-use policy + `[P0]` team enablement (`ASP-X08`), blocking manipulative/social-scoring use cases in `S00` Step 2 |
| **Aug 2, 2025 (`in force`)** | **Chapter V `GPAI` (`Arts. 51–55`), `Art. 53` Copyright Disclosures & `Art. 55(1)(c)` Incidents** | Track third-party frontier model disclosures & `AI BOM` provenance during `TPRM` (`ASP-X07 §3`, `D14`) |
| **Aug 2, 2026 (`in force`)** | **`Art. 50` AI Transparency** & National Governance Bodies | Display mandatory user-facing AI interaction & synthetic-content notices (`S12`, `S13`, `X01`) |
| **Dec 2, 2026 (`in force`)** | **Expanded `Art. 5` Prohibitions (`NCII` / `CSAM` generation bans)** | Gate generative image/audio/text endpoints against prohibited non-consensual intimate & CSAM outputs during `S00` Step 2 & safety evals |
| **Aug 2, 2027** | **`Art. 57` National Sandboxes** & **`Art. 111(3)` Legacy Pre-Aug-2025 `GPAI` Transition** | Track pre-August-2025 vendor GPAI checkpoints reaching full Chapter V compliance (`ASP-X07 §3`) |
| **Dec 2, 2027 *(deferred from Aug 2026 by Reg. 2026/1744)*** | **Standalone `Annex III` High-Risk (`Arts. 9–15`), `Art. 27` `FRIA`, & `Art. 73` Serious Incidents** | **High-risk domains (`credit/essential banking` `S12`/`S13`, regulated HR scoring):** Risk Management (`D12`), Data (`Art. 10 -> D15`), Logging (`Art. 12 -> K30`), Human Oversight (`Art. 14 -> D06`), Cybersecurity (`Art. 15 -> D01/K29`), & `Art. 73` (`D13`). **Scope note:** `Art. 27(1)` **`FRIA` applies specifically to public bodies, private entities providing public services, and Annex III point 5(b)/(c) creditworthiness/insurance risk-assessment deployers** (`private-sector internal HR deployers like S04 run GDPR Art. 35 DPIAs instead`) |
| **Aug 2, 2028 *(deferred from Aug 2027 by Reg. 2026/1744)*** | **`Annex I` (`Art. 6(1)`) Embedded Product-Safety AI** | Coordinate AI safety/security conformity alongside medical-device, machinery, automotive, and aviation harmonized product assessments |
| **Substantial Modification (`Art. 25`)** | Modifying general-purpose model purpose or safety profile | Performing heavy downstream `SFT`/`LoRA` fine-tuning or repurposing a generic LLM into an Annex III HR/credit workflow can reclassify a **Deployer** as an EU AI Act **Provider** — check Legal during `S00` Step 2! |

> [!WARNING]
> **EU AI Act `Art. 25` reclassification risk:** Heavy downstream `SFT`/`LoRA` fine-tuning or repurposing a general-purpose model into a high-risk HR, credit, or eligibility workflow can legally reclassify a **Deployer** into a **Provider** with full conformity, logging, and post-market monitoring obligations.

### Regulated-Vertical Architectural Profiles

- **Healthcare (`HIPAA` / `HITECH`):** Execute end-to-end **BAAs** across LLM APIs, vector stores, embeddings/rerankers, and **`K30` tracing collectors** (never ship PHI to third-party SaaS telemetry without BAA + encryption); enforce Safe Harbor scrubbing (`K19`/`K28`), `Minimum Necessary` pre-retrieval ACLs (`D08`), and human clinical sign-off (`D06`) on care recommendations.
- **Finance (`SOX ITGC` & Model Risk `SR 11-7`):** Enforce strict **Segregation of Duties (`SoD`)** across AI coding/ops agents (`D09`, `S03`): the identity invoking a coding agent in PR generation must NEVER self-approve merges or production deploys into SOX-in-scope ERP/financial repos; for automated credit/risk agents, document Federal Reserve **`SR 11-7` / OCC Model Risk Management** conceptual soundness, challenger benchmarks (`K29`), and ongoing drift monitoring.
- **Payment Card Industry (`PCI-DSS v4.0` CDE):** Isolate the **Cardholder Data Environment (`CDE`)** completely from LLM prompts, RAG stores, audio transcriptions, and SIEM indices (`K19`): terminate card PAN/CVV (`DTMF` / tokenizers) *before* LLM audio/text ingestion (`S12`, `S13`), and pass only non-sensitive token IDs into checkout/refund harnesses (`S05`).

### NIST AI RMF (`AI 600-1`) & ISO/IEC 42001 Clauses + Annex A Crosswalk

| Compliance domain (`PDCA`) | Standard clauses & NIST `AI 600-1` risk areas | Mapped primer chapters & auditable evidence |
|---|---|---|
| **Governance, Scope & SoA (`Plan`)** | `NIST AI RMF Govern` · `ISO 42001 Clauses 4–6` (`6.1.2` AI Risk Assessment, **`6.1.3` Statement of Applicability / `SoA`**, `6.1.4` Impact Assessment) & `A.2 / A.3` | [`D12`](D12-secure-ai-sdlc.md) (`4-tier Risk Matrix + single-A RACI`), [`D16`](D16-standards-map.md), [`ASP-X07`](../../09-practice/ai-launch-governance.md) (`LRR + Waivers`), [`ASP-X08`](../../09-practice/team-enablement-guide.md) |
| **Impact, Design & Threat Mapping (`Plan`)** | `NIST AI RMF Map` (`AI 600-1` Confabulation, Human-AI Configuration, Security/Privacy) · `ISO 42001 A.5` (`A.5.2–A.5.5`) & `Clauses 7–8` | [`S00`](../../08-system-design/S00-design-review-method.md), [`F05`](../../01-security-fundamentals/F05-threat-modeling.md), [`T04`](../../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md), [`004` Crosswalk](../../00-start-here/004-rosetta-stone-crosswalk.md) |
| **Testing, Verification & Internal Audit (`Check`)** | `NIST AI RMF Measure` (`AI 600-1` Information Security, Reliability/Eval) · `ISO 42001 A.6.2.5` (`Verification & Validation`) · **`Clauses 9.1–9.3`** (`Monitoring, Internal Audit, Management Review`) | [`K29`](../techniques/K29-red-teaming-evals.md) (PR + nightly `N=20` + GA `N=100` + Customer Gold Dataset), [`X01`](../../09-practice/agent-builder-checklist.md), [`ASP-X07`](../../09-practice/ai-launch-governance.md) (LRR audits) |
| **Data, Privacy & Value Chain (`Do`)** | `AI 600-1` (`Data Privacy`, `Value Chain / Component Integration`) · `ISO 42001 A.4 / A.7 / A.10` (`Third-Party & Customer Relationships`) | [`D14`](D14-ai-supply-chain-program.md) (`AI BOM` + Shadow MCP), [`D15`](D15-data-governance.md) (`ZDR`/`BYOK`/topologies), [`ASP-X07 §3`](../../09-practice/ai-launch-governance.md) (`Tier A/B TPRM`) |
| **Runtime Use, Transparency & IR (`Do / Act`)** | `NIST AI RMF Manage` · `ISO 42001 A.9` (**`A.9.3` Human Oversight, `A.9.4` Operational Monitoring**) · **`A.8.2–A.8.5`** (`Interested Parties` + `EU AI Act Art. 50` notices) · `Clause 10` | [`D06`](../patterns/D06-human-in-the-loop.md), [`K30`](../techniques/K30-observability.md), [`D13`](D13-detection-and-ir.md) (`SEV-1..3`, kill switches, quarterly [`ASP-X08`](../../09-practice/team-enablement-guide.md) drills) |

### Quantitative CISO Security Metrics (`KPIs`/`KRIs`) & Exception Governance

| Metric (`KPI` / `KRI`) | Definition & telemetry source | Target operating band |
|---|---|---|
| **`AI BOM` & Shadow-AI Coverage (`KPI`)** | `%` of production models, MCP servers, & IDE extensions registered in `D14` vs discovered via `CASB`/`EDR` (`MCP09`) | `>= 98%` registered; zero unapproved `stdio`/remote prod MCPs |
| **MCP Manifest Pinning Rate (`KPI`)** | `%` of connected MCP servers enforcing canonical SHA-256 `tools/list` pinning (`K16`, `S08`) | `100%` of external & enterprise-gateway MCP connectors |
| **Deterministic Gate + Scoped Auth (`KPI`)** | `%` of high-risk mutating/egress tools fronted by `PEP/PDP` (`K14`) + `RFC 8707`/`8693` short-TTL tokens (`K20`) | `100%` in Beta & Enterprise GA (`no standing admin PATs`) |
| **CI Security-Eval Coverage (`KPI`)** | `%` of agent repos running `<90s` deterministic PR gates + nightly `N >= 20` (Beta) / `N >= 100` (GA / Tier 3–4, `<= 3%` 95% UB) live-model suites (`K29`, `D12`, `ASP-X07`) | `100%` of GA apps; zero post-SFT/LoRA promotions without `K29` run |
| **Canary `MTTD` & Kill-Switch `MTTR` (`KRI`)** | Median time from canary alert (`K24`) to automated connector disable / OBO revocation (`D13`) | `MTTD <= 5 min`; `Kill-switch MTTR <= 15 min` (quarterly drill) |
| **Overdue Bounded-Waiver Debt (`KRI`)** | Count of active **`<= 30d` Rule-of-Two Leg-3** waivers (`with [P0] HITL + blast caps`) or `<= 90d` `[P1]`/`[P2]` waivers (`ASP-X07 §2`) past expiry *(core `[P0]` blockers are strictly non-waivable)* | **`0` expired waivers**; gateway auto-blocks lapsed exceptions |

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Web & cloud security has `ISO 27001` + `SOC 2` (audit management), `NIST CSF` (risk program), `OWASP Top 10` (developer risks), and `MITRE ATT&CK` (adversary TTPs). AI simply added domain-specific layers on top of those exact slots (`004`).
- **Why it matters for AI & agents:** Compliance teams and engineers talk past each other when someone drops "We need EU AI Act" while an engineer asks `"Does that mean RFC 8707 audience checks on MCP?"` Use this map plus [`004 · Rosetta Stone Crosswalk`](../../00-start-here/004-rosetta-stone-crosswalk.md) to translate from compliance mandates down to runnable technical controls (`D01`–`K30`, `L00`–`L21`).

## Common misconceptions

- **"We are ISO 42001 certified, so we cannot get prompt-injected."** → False. Management-system standards verify governance processes and risk reviews (`Plan-Do-Check-Act`), **not** whether your specific MCP endpoint enforces path canonicalization (`L08`) or Rule-of-Two (`D04`).
- **"`OWASP LLM Top 10` and `Agentic Top 10` replace each other."** → False. They complement one another: `LLM01–LLM10` (`2025`) addresses model/RAG/output/supply risks, while `ASI01–ASI10` (`2026`, released Dec 2025) specifically covers tool misuse, multi-agent cascades, memory persistence, and rogue agency (`004`).
- **"MITRE ATLAS only covers image evasion attacks."** → False. Modern ATLAS updates actively track LLM prompt injection (`AML.T0051`), RAG poisoning, context persistence (`AML.T0080`), agentic exploitation, and ML supply-chain compromises.

## ✅ Check yourself

<details><summary>Question 1: Which two artifacts give you concrete developer/agent threat checklists vs certifiable company management governance?</summary>

Use **OWASP LLM (`2025`) + Agentic (`2026`) + MCP Top 10** for engineering threat checklists; use **ISO/IEC 42001** (paired with **NIST AI RMF**) for organizational audit management systems.

</details>

<details><summary>Question 2: Where do you look when writing adversary-emulation TTPs and SOC detections for AI agents (`D13`)?</summary>

**MITRE ATLAS (`AML.T*`)**, which adapts the `ATT&CK` tactic/technique vocabulary directly to ML and agentic intrusions ([Rosetta Stone crosswalk](../../00-start-here/004-rosetta-stone-crosswalk.md)).

</details>

<details><summary>Question 3: How does NIST AI 600-1 extend NIST AI RMF 1.0 specifically for LLMs and agents?</summary>

`NIST AI 600-1` (Generative AI Profile) maps the four high-level RMF functions (Govern, Map, Measure, Manage) down to specific generative risks including prompt injection, confabulation/misinformation, data privacy, and supply-chain provenance.

</details>

## Further reading

- [004 · Rosetta Stone Crosswalk](../../00-start-here/004-rosetta-stone-crosswalk.md) (verbatim chapter-by-chapter mapping across OWASP LLM `2025`, OWASP Agentic `2026`, MCP Top 10, MITRE ATLAS, and NIST)
- [S14 · Multi-tenant LLM serving platform](../../08-system-design/S14-llm-serving-platform.md) (weight/SBOM provenance, tenant KV isolation, and `D13` quarantine SLA)
- OWASP GenAI Security Project: [`LLM Top 10 (2025)`](https://genai.owasp.org/llm-top-10/) · [`Agentic Top 10 (2026)`](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D15 · Data governance for AI](D15-data-governance.md) · [📚 Part 7C](README.md) · [Next: S00 · How to approach an AI security design review ➡](../../08-system-design/S00-design-review-method.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
