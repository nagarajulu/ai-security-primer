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
| **CISO / Security Architecture** | `SOC 2 Type II` + `ISO 27001` + `ISO/IEC 42001` | Signed Data-Flow Diagram (`S00`), Rule-of-Two disposition (`T04`), MCP gateway / egress architecture (`S08`), and incident kill-switch runbook (`D13`) |
| **GRC / Third-Party Risk (`TPRM`)** | `HECVAT` / `SIG` / `AI BOM` (CoSAI) | Model & MCP server inventory (`D14`), subprocessor list, tenant isolation matrix (`D15`), and immutable audit-log retention proof (`K30`) |
| **Privacy & Legal** | `GDPR Art. 28` DPA · `HIPAA` BAA · `Zero-Data-Retention (ZDR)` · EU AI Act | ZDR provider contract addendum, cross-tenant KV/cache isolation proof (`D15`), PII redaction pipeline (`K28`), and user AI-transparency notice |
| **Product & Platform Engineering** | `PCI-DSS` scope · `NIST AI 600-1` · `OWASP ASI01–ASI10` | Completed `[P0]` gates from [Agent-Builder Checklist](../../09-practice/agent-builder-checklist.md), CI eval/red-team test pass (`K29`), and read-only/sandbox bounds (`K17`) |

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
