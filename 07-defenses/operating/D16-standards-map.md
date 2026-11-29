<!-- asp:meta id=D16 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Standards & governance map

> **ASP-D16** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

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

### EU AI Act (`2025–2027`) Milestones, Roles & Control Mappings

| Milestone / trigger | In-force scope (`by late 2026`) | Engineering impact & primer control mapping |
|---|---|---|
| **Feb 2025 (`in force`)** | **`Art. 4` AI Literacy** & **`Art. 5` Prohibited Practices** | Enforce acceptable-use policy + `[P0]` team enablement (`ASP-X08`), blocking manipulative/social-scoring use cases in `S00` Step 2 |
| **Aug 2025 (`in force`)** | **Chapter V `GPAI` Rules & Systemic Risk** | Track third-party frontier model disclosures & `AI BOM` provenance during `TPRM` (`ASP-X07`, `D14`) |
| **Aug 2026 (`in force`)** | **`Annex III` High-Risk Systems (`Arts. 9–15`), `Art. 27` `FRIA`, & `Art. 50` Transparency** | **Employment/HR (`S04` PIPs/hiring)** & **Essential private banking/credit (`S12`/`S13`)** often fall into **Annex III High-Risk**: requires Risk Management (`D12`), Data Governance (`Art. 10 -> D15`), Auto-Logging (`Art. 12 -> K30`), Human Oversight (`Art. 14 -> D06`), Cybersecurity/Accuracy (`Art. 15 -> D01/K29`), `FRIA` (`Art. 27`), and chatbot/synthetic-media labeling (`Art. 50`) |
| **Substantial Modification (`Art. 25`)** | Modifying general-purpose model purpose or safety profile | Performing heavy downstream `SFT`/`LoRA` fine-tuning or repurposing a generic LLM into an Annex III HR/credit workflow can reclassify a **Deployer** as an EU AI Act **Provider** — check Legal during `S00` Step 2! |

> [!WARNING]
> **EU AI Act `Art. 25` reclassification risk:** Heavy downstream `SFT`/`LoRA` fine-tuning or repurposing a general-purpose model into a high-risk HR, credit, or eligibility workflow can legally reclassify a **Deployer** into a **Provider** with full conformity, logging, and post-market monitoring obligations.

### Regulated-Vertical Architectural Profiles

- **Healthcare (`HIPAA` / `HITECH`):** Execute end-to-end **BAAs** across LLM APIs, vector stores, embeddings/rerankers, and **`K30` tracing collectors** (never ship PHI to third-party SaaS telemetry without BAA + encryption); enforce Safe Harbor scrubbing (`K19`/`K28`), `Minimum Necessary` pre-retrieval ACLs (`D08`), and human clinical sign-off (`D06`) on care recommendations.
- **Finance (`SOX ITGC` & Model Risk `SR 11-7`):** Enforce strict **Segregation of Duties (`SoD`)** across AI coding/ops agents (`D09`, `S03`): the identity invoking a coding agent in PR generation must NEVER self-approve merges or production deploys into SOX-in-scope ERP/financial repos; for automated credit/risk agents, document Federal Reserve **`SR 11-7` / OCC Model Risk Management** conceptual soundness, challenger benchmarks (`K29`), and ongoing drift monitoring.
- **Payment Card Industry (`PCI-DSS v4.0` CDE):** Isolate the **Cardholder Data Environment (`CDE`)** completely from LLM prompts, RAG stores, audio transcriptions, and SIEM indices (`K19`): terminate card PAN/CVV (`DTMF` / tokenizers) *before* LLM audio/text ingestion (`S12`, `S13`), and pass only non-sensitive token IDs into checkout/refund harnesses (`S05`).

### NIST AI RMF (`AI 600-1`) & ISO/IEC 42001 Annex A Traceability Crosswalk

| Compliance domain | Standard reference | Mapped primer chapters & auditable evidence |
|---|---|---|
| **Governance, Roles & Policy** | `NIST AI RMF Govern` · `ISO 42001 A.2 / A.3` | [`D12`](D12-secure-ai-sdlc.md) (`RACI + change materiality`), [`D16`](D16-standards-map.md), [`ASP-X07`](../../09-practice/ai-launch-governance.md) (`LRR + Waivers`), [`ASP-X08`](../../09-practice/team-enablement-guide.md) |
| **Impact, Mapping & Design Review** | `NIST AI RMF Map` (`AI 600-1`) · `ISO 42001 A.5` | [`S00`](../../08-system-design/S00-design-review-method.md), [`F05`](../../01-security-fundamentals/F05-threat-modeling.md), [`T04`](../../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md), [`004` Crosswalk](../../00-start-here/004-rosetta-stone-crosswalk.md) |
| **Testing, Evaluation & Assurance** | `NIST AI RMF Measure` · `ISO 42001 A.6.2 / A.9` | [`K29`](../techniques/K29-red-teaming-evals.md) (CI eval thresholds + Clopper-Pearson bounds), [`X01`](../../09-practice/agent-builder-checklist.md) |
| **Data, Privacy & Supply Chain (`TPRM`)** | `ISO 42001 A.4 / A.7 / A.10` · `AI 600-1` | [`D14`](D14-ai-supply-chain-program.md) (`AI BOM` + Shadow MCP), [`D15`](D15-data-governance.md) (`ZDR`/`BYOK`/topologies), [`ASP-X07 §3`](../../09-practice/ai-launch-governance.md) (`TPRM`) |
| **Runtime Oversight, Logging & IR** | `NIST AI RMF Manage` · `ISO 42001 A.6.2 / A.8` | [`D06`](../patterns/D06-human-in-the-loop.md), [`K30`](../techniques/K30-observability.md), [`D13`](D13-detection-and-ir.md) (`SEV-1..3` + kill switches) |

### Quantitative CISO Security Metrics (`KPIs`/`KRIs`) & Exception Governance

| Metric (`KPI` / `KRI`) | Definition & telemetry source | Target operating band |
|---|---|---|
| **`AI BOM` & Shadow-AI Coverage (`KPI`)** | `%` of production models, MCP servers, & IDE extensions registered in `D14` vs discovered via `CASB`/`EDR` (`MCP09`) | `>= 98%` registered; zero unapproved `stdio`/remote prod MCPs |
| **MCP Manifest Pinning Rate (`KPI`)** | `%` of connected MCP servers enforcing canonical SHA-256 `tools/list` pinning (`K16`, `S08`) | `100%` of external & enterprise-gateway MCP connectors |
| **Deterministic Gate + Scoped Auth (`KPI`)** | `%` of high-risk mutating/egress tools fronted by `PEP/PDP` (`K14`) + `RFC 8707`/`8693` short-TTL tokens (`K20`) | `100%` in Beta & Enterprise GA (`no standing admin PATs`) |
| **CI Security-Eval Coverage (`KPI`)** | `%` of agent repos running `<90s` deterministic PR gates + nightly `N >= 20` live-model suites (`K29`, `D12`) | `100%` of GA apps; zero post-SFT/LoRA promotions without `K29` run |
| **Canary `MTTD` & Kill-Switch `MTTR` (`KRI`)** | Median time from canary alert (`K24`) to automated connector disable / OBO revocation (`D13`) | `MTTD <= 5 min`; `Kill-switch MTTR <= 15 min` (quarterly drill) |
| **Overdue Rule-of-Two Waiver Debt (`KRI`)** | Count of active three-leg or `[P1]`/`[P2]` waivers (`ASP-X07 §2`) past `30/90-day` expiry SLA | **`0` expired waivers**; gateway auto-blocks lapsed exceptions |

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
- OWASP GenAI Security Project: [`LLM Top 10 (2025)`](https://genai.owasp.org/llm-top-10/) · [`Agentic Top 10 (2026)`](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D15 · Data governance for AI](D15-data-governance.md) · [📚 Part 7C](README.md) · [Next: S00 · How to approach an AI security design review ➡](../../08-system-design/S00-design-review-method.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
