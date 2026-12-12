<!-- asp:meta id=001 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# How to use this primer

> **ASP-001** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

This primer is organized as a **layered textbook**: start with classic security principles, learn just enough about how AI and agents work to draw trust boundaries, understand why AI breaks traditional defenses, and then study real breaches, defenses, and hands-on labs. You do not have to read cover-to-cover — pick a track from [Study plans](002-study-plans.md).

## 🧠 Everyday analogy

Learning AI security by memorizing prompt-injection tricks without knowing security fundamentals is like learning to fix modern hybrid cars without knowing how brakes, steering, or electricity work. Every new model looks mysterious until you recognize the classic subsystem underneath.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    P1["Part 1 · Security fundamentals<br/>(F01-F23)"]:::trusted --> P3["Part 3 · Why AI breaks security<br/>(T01-T06)"]:::untrusted
    P2["Part 2 · How AI & agents work<br/>(P01-P11)"]:::neutral --> P3
    P3 --> P4["Parts 4 & 5 · Attacks<br/>(A01-A23, M01-M06)"]:::untrusted
    P3 --> P6["Part 6 · Breach anatomies<br/>(B01-B18)"]:::untrusted
    P4 --> P7["Part 7 · Defenses & techniques<br/>(D01-D16, K01-K30)"]:::control
    P6 --> P7
    P7 --> P8["Part 8 · Secure architectures<br/>(S00-S14)"]:::external
    P7 --> P9["Part 9 · Labs & practice<br/>(L00-L24)"]:::external
```

Parts 1 and 2 build the mental model so that Parts 3 through 9 fit together instead of feeling like unrelated lists of bugs.

## How it works

### Difficulty levels

Every page carries one difficulty badge near the top:

| Badge | Audience | What it assumes |
|---|---|---|
| 🟢 **101** | Curious reader or newcomer | General software familiarity; security terms are explained from scratch |
| 🟡 **201** | Software or AI engineer | Familiarity with HTTP, APIs, JSON, and basic LLM/tool-calling concepts |
| 🔴 **301** | Security engineer or architect | Comfort with threat modeling, authorization models, and distributed systems |

### Page status badges

This repository separates what is drafted from what is planned so readers always know what is ready:

| Badge | Metadata status | Meaning |
|---|---|---|
| 🚧 **Planned** | `status=planned` | Outline stub generated from [`scripts/curriculum.json`](../scripts/curriculum.json) |
| ✍️ **Draft** | `status=draft` | Written, diagrams checked, and sources verified; awaiting broader review |
| 👀 **Review** | `status=review` | Under peer/community review |
| ✅ **Reviewed** | `status=reviewed` | Reviewed against the [evidence policy](../CONTRIBUTING.md#evidence-policy) with a `YYYY-MM` review stamp |

### Evidence badges

Real incidents and security claims carry an evidence badge showing *how strong* the claim is:

| Badge | Meaning |
|---|---|
| 🟥 | **Exploited in the wild** — observed against real production users or infrastructure |
| 🟧 | **CVE or vendor-confirmed** — confirmed by a vendor advisory, patch, or CVE/GHSA |
| 🟨 | **Researcher proof of concept** — demonstrated against a product or realistic setup |
| 🟦 | **Academic result** — published in peer-reviewed or preprint research |
| ⬜ | **Hypothetical** — illustrative threat model or synthetic example |

### Six page templates

Pages follow consistent templates in [`templates/`](../templates/) so you always know where to look:

- **Concept pages** (Parts 1–3, 5): TL;DR → Everyday analogy → Diagram → Mechanism → Classic/AI bridge → Misconceptions → Self-check questions (`✅ Check yourself`).
- **Attack classes** (Part 4): Classic analog → Trust-boundary DFD & sequence diagram → Variants → Real incidents → Defenses by layer → Framework IDs → Lab link.
- **Breach anatomies** (Part 6): Blameless post-mortem → Timeline → 3 diagrams (system context, attack sequence, fixed architecture) → Root cause in classic principles → Control that breaks the chain.
- **Defenses & techniques** (Part 7): Intuition → Diagram → Mechanism → What it stops vs. what it misses → Costs → Verified citations & maturity.
- **Secure architecture case studies** (Part 8): Requirements → Naive design → Threat model → Collapsible hardened design → Hard edge cases & trade-offs.
- **Break-and-Fix labs** (Part 9 / `labs/`): Offline Python exercises where you exploit a toy agent first and then patch it so automated tests block the attack while preserving normal features.

### Diagram color convention

Every diagram uses the same color palette (defined in [`diagrams/STYLE.md`](../diagrams/STYLE.md)):

- 🟥 **Red** = untrusted or attacker-controlled data (and red dashed boxes = trust boundaries)
- 🟩 **Green** = trusted principal or verified input
- 🟪 **Purple** = confidential or private data
- 🟨 **Amber** = security control or policy enforcement point
- ⬛ **Black** = threat actor
- 🟦 **Blue** = external network or system sink

### Adopt for your engineering team (`drop-in artifacts`)

You don't need to adopt all 161 chapters at once — extract these standalone artifacts straight into your internal handbook or repo (`CC BY 4.0` content / `MIT` code & labs):

| Internal engineering workflow | Drop-in primer artifact | How to use |
|---|---|---|
| **PR & launch security gates** | [`X01` `[P0]` Must-Ship Checklist](../09-practice/agent-builder-checklist.md#p0-day-1-must-ship) + [`X07` LRR & Waivers](../09-practice/ai-launch-governance.md) | Embed `[P0]` checks in PR templates; gate Beta/GA via `X07` & `D12` `CODEOWNERS` |
| **SDK enforcement hooks** | [`X09` SDK & Framework Cookbook](../09-practice/sdk-security-cookbook.md) | Drop copy-pasteable TypeScript & Python wrappers into Vercel AI SDK, MCP, and LangGraph harnesses |
| **Architecture RFC template** | [`S00` 6-Step Design Review](../08-system-design/S00-design-review-method.md) (`S01`–`S14`) | Copy the 6-step table + Day-1 -> Day-90 table into RFC docs |
| **Team onboarding & drills** | [`X08` Enablement & Facilitation Guide](../09-practice/team-enablement-guide.md) + [`labs/`](../labs/README.md) | Run `L01`/`L04`/`L08` offline in Dev Containers/Codespaces during Day-14 onboarding |
| **SDLC & Incident Response** | [`D12` AI SDLC](../07-defenses/operating/D12-secure-ai-sdlc.md) + [`D13` Detection & IR](../07-defenses/operating/D13-detection-and-ir.md) | Adopt RACI ownership, change-materiality tiers, and `SEV-1..3` runbooks |

## 🔁 Classic analog · 🤖 Why this structure exists

Classic references like OWASP Cheat Sheets and WSTG stay useful because every topic has a stable identifier (`ASP-F07`, `ASP-B01`) and separates timeless principles from dated tool lists. When you read about a brand-new CVE next year, check its principle in Part 1 and its layer in Part 7 — you will usually recognize the pattern within minutes.

## Common misconceptions

- **Misconception:** I should skip Part 1 if I already write code. **Correction:** Most AI breaches re-violate classic security ideas like the confused deputy (`ASP-F10`), reference monitors (`ASP-F11`), and same-origin boundaries (`ASP-F15`) that general software engineering rarely teaches explicitly.
- **Misconception:** Reading the attack pages makes a system secure. **Correction:** Attacks show failure modes; Parts 7 and 8 plus the Break-and-Fix labs show how to eliminate entire classes of failures structurally.

## ✅ Check yourself

<details><summary>Question 1: Why does this primer teach classic security principles before prompt injection?</summary>

Because prompt injection and most agentic vulnerabilities are new expressions of classic failures (such as mixing code and data on one channel or confused deputies). Once you know the underlying principle, you can spot both the flaw and its structural fix across unfamiliar tools.

</details>

<details><summary>Question 2: What is the difference between a 🟥 badge and a 🟨 badge on an incident?</summary>

🟥 means real-world exploitation in the wild has been observed and documented; 🟨 means security researchers proved the attack works in a controlled demonstration or proof of concept.

</details>

<details><summary>Question 3: How do Break-and-Fix labs differ from traditional AI security CTFs?</summary>

Traditional CTFs end after you steal a secret or bypass a prompt. Break-and-Fix labs require a second stage where you write a deterministic defense in `app/policy.py` and pass automated tests for both security and normal functionality.

</details>

## Further reading

- [Diagram style guide](../diagrams/STYLE.md)
- [Contributing & evidence policy](../CONTRIBUTING.md)
- [Study plans](002-study-plans.md)

---
<!-- BEGIN:NAV -->
[📚 Part 0](README.md) · [Next: 002 · Study plans ➡](002-study-plans.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
