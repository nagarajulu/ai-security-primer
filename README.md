# The AI Security Primer

**Security fundamentals, AI & agentic breaches, and the techniques that stop them.**

*A free, vendor-neutral, diagram-first study guide for engineers and anyone curious about how AI systems get attacked, how real incidents happened, and how to build systems that don't fall over.*

[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE-CODE)
![Status: v1.0](https://img.shields.io/badge/status-v1.0-blue)
[![Web Reader](https://img.shields.io/badge/reader-GitHub%20Pages-0969da)](https://nagarajulu.github.io/ai-security-primer/)

**[📖 Web Reader + PDF Export](https://nagarajulu.github.io/ai-security-primer/)** *(interactive sidebar, light/dark toggle, and single-page or whole-Part vector PDF export — or run `python3 scripts/build_site.py --serve 8765` locally)*

<!-- BEGIN:PROGRESS -->
**Progress:** 161 reviewed · 0 drafts · 161 pages total · 25 / 25 labs ready
<!-- END:PROGRESS -->

> [!NOTE]
> ✅ **Complete first edition (v1.0): all 161 primer pages and 25 hands-on labs are reviewed, diagram-checked, and source-verified.** Contributions, corrections, and additional lab scenarios are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Why this exists

> *Almost every AI breach is a classic security principle being broken again in a new medium. Learn the principles once, and you can spot them in every incident, attack and defense.*

AI systems — chatbots, RAG apps, coding agents, MCP-connected tools, multi-agent workflows — have created a wave of new incidents. Underneath the new vocabulary, most of them are old lessons: **code mixed with data**, **confused deputies**, **missing least privilege**, **unchecked egress**, **insecure defaults**, **poisoned supply chains**.

This primer teaches it in that order:

1. **Part 1 — Security fundamentals**: the security concepts every later page builds on (useful as a standalone refresher).
2. **Part 2 — How AI, LLMs & agents work**: just enough internals to see where the trust boundaries are.
3. **Part 3 — Why AI breaks security**: the handful of ideas that explain most incidents.
4. **Parts 4–7 — Attacks, real breaches, and defenses**: every attack mapped to its classic analog, real incidents dissected step by step, and the techniques and algorithms that stop them.
5. **Parts 8–9 — Secure architectures & hands-on practice**: illustrative secure architecture case studies, Break-and-Fix labs, checklists, and self-check review Q&A.

**What makes it different:** one original diagram per concept · breach post-mortems with attack-sequence diagrams · a crosswalk across OWASP, MITRE ATLAS and NIST · labs where you *fix* the system, not just break it · evidence levels on every claim · no vendor pitches.

---

## 🗺️ The whole field in one picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    F["🧱 Part 1 · Fundamentals<br/>CIA · threat modeling · least privilege<br/>confused deputy · IFC · sandboxing"]:::trusted
    P["🤖 Part 2 · How AI works<br/>LLMs · RAG · tools · agents · MCP"]:::secret
    T["💥 Part 3 · Why AI breaks security<br/>code/data collapse · lethal trifecta<br/>model ≠ boundary · excessive agency"]:::untrusted
    A["🗡️ Parts 4 & 5 · Attacks<br/>LLM & agent · classic ML"]:::untrusted
    B["🔬 Part 6 · Breach anatomies<br/>real incidents, step by step"]:::untrusted
    D["🛡️ Part 7 · Defenses<br/>patterns · techniques · operations"]:::control
    S["🏗️ Part 8 · Secure architectures<br/>case studies"]:::external
    L["🎯 Part 9 · Practice<br/>labs · checklists · review Q&A"]:::external

    F --> T
    P --> T
    T --> A
    T --> B
    A <--> B
    A --> D
    B --> D
    D --> S --> L
```

---

## ⚡ Start in 30 minutes (shipping an LLM/MCP feature this week)

Short on time before a release? Read and run these four items first:

1. **[ASP-P05 · Tool calling & the agent loop](02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md)** (5 min) — see how tool results re-enter the prompt.
2. **[ASP-T04 · The lethal trifecta & the agents rule of two](03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)** (7 min) — spot whether untrusted input + private data + egress meet in one session.
3. **[Lab L04 · Break & fix the lethal trifecta](labs/L04-lethal-trifecta/README.md)** (12 min, offline) — exploit an agent inbox and enforce session taint isolation.
4. **`[P0]` Day-1 Must-Ship gates in [Agent-builder security checklist](09-practice/agent-builder-checklist.md#p0-day-1-must-ship)** (6 min) — block credential theft, SSRF, and destructive writes before launch.

> **Adopting this primer for your engineering team?** Start with the drop-in artifacts: [`X01` PR checklist](09-practice/agent-builder-checklist.md#p0-day-1-must-ship), [`S00` 6-step RFC design review](08-system-design/S00-design-review-method.md), [`D12` / `D13` SDLC & IR runbooks](07-defenses/operating/D12-secure-ai-sdlc.md), [`X07` launch/waiver/TPRM templates](09-practice/ai-launch-governance.md), and [`X08` study-group, drill & onboarding kit](09-practice/team-enablement-guide.md).

---

## 📚 Study guide

| Track | Audience | Suggested path (matches `002-study-plans.md`) | Time |
|---|---|---|---|
| **Track A** | 🔄 **Refreshing security fundamentals** | Core [Part 1 `101` (`F01`–`F04`, `F06`, `F07`, `F10`, `F12`, `F18`, `F20`)](01-security-fundamentals/README.md) → `201` (`F05`, `F08`, `F09`, `F11`) → [`F22` cheat sheet](01-security-fundamentals/F22-fundamentals-to-ai-cheatsheet.md) → [`T01`/`T04`](03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) | 2–3 days (`~4–5 hrs`) |
| **Track B** | 🧑‍🎓 **Curious, no security/ML background** | [`003`](00-start-here/003-the-whole-field.md) → [`P01`, `P02`, `P05`, `P11`](02-how-ai-and-agents-work/README.md) → [`F01`–`F04`, `F06`, `F10`, `F12`, `F18`](01-security-fundamentals/README.md) → [`T01`–`T04`](03-why-ai-breaks-security/README.md) + [`L00`](labs/L00-setup/README.md) → [`A01`, `A02`, `A04`, `A14`, `A20`](04-attack-classes/README.md) + [`B08`, `B15`](06-breach-anatomies/README.md) (`101`-only! · *optional `201`: `B01`, `B02`, `B05`*) | ~1 week (`~3.5 hrs`) |
| **Track C** | 👩‍💻 **Engineer building AI apps & agents** | Prereqs (`F04`, `F07`, `F10`, `F12`, `F18`, `F20` before `F08`, `F09`, `F11`, `P07`) → [`T01`–`T04`](03-why-ai-breaks-security/README.md) + [`L00`–`L08`](labs/README.md) → [`A01`–`A10`, `B01`–`B05`](04-attack-classes/README.md), [`D01`–`D09`](07-defenses/patterns/README.md), [`X09`](09-practice/sdk-security-cookbook.md) → [`S00`](08-system-design/S00-design-review-method.md), [`[P0]` checklist](09-practice/agent-builder-checklist.md#p0-day-1-must-ship) & [`X08`](09-practice/team-enablement-guide.md) | 6–8 weeks (`~4–5 hrs/wk`) |
| **Track D** | 🛡️ **Security engineer / design reviewer** | [`P07`, `P08`, `P11`](02-how-ai-and-agents-work/README.md) + [`T01`–`T06`](03-why-ai-breaks-security/README.md) + [`004`](00-start-here/004-rosetta-stone-crosswalk.md) → [Parts 4–6 (`A01`–`A23`, `M01`–`M06`, `B01`–`B18`)](06-breach-anatomies/incident-atlas.md) → [Part 7 (`D01`–`D16`, `K01`–`K30`)](07-defenses/patterns/README.md) → [`S00`–`S14`](08-system-design/README.md) + [`L01`–`L24`](labs/README.md) + [`X03` Q&A](09-practice/self-check-qa.md) | 2–4 weeks (`~6–8 hrs/wk`) |
| **Track E** | 🏛️ **Technical leader / GRC** | [`T02`, `T04`](03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) + [`S00`](08-system-design/S00-design-review-method.md) → [`B01`, `B04`, `B08`, `B15`](06-breach-anatomies/B15-your-agent-speaks-for-you.md) + [`incident-atlas`](06-breach-anatomies/incident-atlas.md) + [`S04`/`S05`/`S12`](08-system-design/README.md) → [`D12`–`D16`](07-defenses/operating/D16-standards-map.md) → [`X01`](09-practice/agent-builder-checklist.md) + [`X07`](09-practice/ai-launch-governance.md) + [`X08`](09-practice/team-enablement-guide.md) | ~1 day (`~4–6 hrs`) |
| **Track F** | 🚀 **Forward Deployed / Solutions Architect** | [`S00`](08-system-design/S00-design-review-method.md) + [`P04`, `P07`, `P11`, `T04`](02-how-ai-and-agents-work/README.md) → [`D06`, `D10`, `D12`–`D16`, `K29`](07-defenses/operating/D15-data-governance.md) → [`S04`, `S05`, `S08`, `S11`–`S14`](08-system-design/README.md) → [`X01`, `X07`](09-practice/ai-launch-governance.md) + [`L04`, `L09`, `L10`](labs/README.md) | ~1 week (`~5–7 hrs`) |

Detailed, checkbox-style plans: [Study plans](00-start-here/002-study-plans.md).

**Levels:** 🟢 101 (no background needed) · 🟡 201 (engineers building with AI) · 🔴 301 (security engineers & architects)

---

## 🧭 Part 0 — Start Here

[Browse dedicated Part index →](00-start-here/README.md)

<details><summary><strong>Part 0 index · 4 pages (Start Here)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part0 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-001 | [How to use this primer](00-start-here/001-how-to-use.md) | 🟢 101 | ✅ |
| ASP-002 | [Study plans](00-start-here/002-study-plans.md) | 🟢 101 | ✅ |
| ASP-003 | [The whole field in one picture](00-start-here/003-the-whole-field.md) | 🟢 101 | ✅ |
| ASP-004 | [The Rosetta Stone (crosswalk)](00-start-here/004-rosetta-stone-crosswalk.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part0 -->

</details>

## 🧱 Part 1 — Security Fundamentals

The refresher track: the vocabulary, principles, and classic mechanisms that every AI risk in this primer is built on. Each page ends with a *"🤖 Why it matters for AI"* box.

[Browse dedicated Part index →](01-security-fundamentals/README.md)

<details><summary><strong>Part 1 index · 23 pages (Security Fundamentals)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part1 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-F01 | [Security vocabulary](01-security-fundamentals/F01-security-vocabulary.md) | 🟢 101 | ✅ |
| ASP-F02 | [The vulnerability ecosystem](01-security-fundamentals/F02-vulnerability-ecosystem.md) | 🟢 101 | ✅ |
| ASP-F03 | [CIA triad, AAA & friends](01-security-fundamentals/F03-cia-aaa.md) | 🟢 101 | ✅ |
| ASP-F04 | [Trust boundaries & data-flow diagrams](01-security-fundamentals/F04-trust-boundaries-dfd.md) | 🟢 101 | ✅ |
| ASP-F05 | [Threat modeling](01-security-fundamentals/F05-threat-modeling.md) | 🟡 201 | ✅ |
| ASP-F06 | [Secure design principles](01-security-fundamentals/F06-secure-design-principles.md) | 🟢 101 | ✅ |
| ASP-F07 | [Authentication](01-security-fundamentals/F07-authentication.md) | 🟢 101 | ✅ |
| ASP-F08 | [Authorization models](01-security-fundamentals/F08-authorization-models.md) | 🟡 201 | ✅ |
| ASP-F09 | [OAuth 2.x & OIDC for humans and machines](01-security-fundamentals/F09-oauth-oidc.md) | 🟡 201 | ✅ |
| ASP-F10 | [Least privilege, ambient authority & the confused deputy](01-security-fundamentals/F10-least-privilege-confused-deputy.md) | 🟢 101 | ✅ |
| ASP-F11 | [Reference monitors, complete mediation & TOCTOU](01-security-fundamentals/F11-reference-monitors-toctou.md) | 🟡 201 | ✅ |
| ASP-F12 | [The injection family tree](01-security-fundamentals/F12-injection-family-tree.md) | 🟢 101 | ✅ |
| ASP-F13 | [Input validation, output encoding & canonicalization](01-security-fundamentals/F13-validation-encoding-canonicalization.md) | 🟡 201 | ✅ |
| ASP-F14 | [Classic web vulnerabilities you will meet again in AI tools](01-security-fundamentals/F14-classic-web-vulns.md) | 🟡 201 | ✅ |
| ASP-F15 | [Web platform security](01-security-fundamentals/F15-web-platform-security.md) | 🟡 201 | ✅ |
| ASP-F16 | [Isolation & sandboxing](01-security-fundamentals/F16-isolation-sandboxing.md) | 🟡 201 | ✅ |
| ASP-F17 | [Information-flow control, made intuitive](01-security-fundamentals/F17-information-flow-control.md) | 🟡 201 | ✅ |
| ASP-F18 | [Cryptography & secrets essentials](01-security-fundamentals/F18-crypto-secrets.md) | 🟢 101 | ✅ |
| ASP-F19 | [Software supply-chain security](01-security-fundamentals/F19-supply-chain.md) | 🟡 201 | ✅ |
| ASP-F20 | [Logging, detection & incident response](01-security-fundamentals/F20-logging-detection-ir.md) | 🟢 101 | ✅ |
| ASP-F21 | [Human factors & social engineering](01-security-fundamentals/F21-human-factors.md) | 🟢 101 | ✅ |
| ASP-F22 | [Fundamentals → AI cheat sheet](01-security-fundamentals/F22-fundamentals-to-ai-cheatsheet.md) | 🟢 101 | ✅ |
| ASP-F23 | [Post-quantum cryptography & AI](01-security-fundamentals/F23-post-quantum-cryptography.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part1 -->

</details>

## 🤖 Part 2 — How AI, LLMs & Agents Work

Just enough ML, LLM, RAG, agent, and protocol internals for a security person to see where the trust boundaries are.

[Browse dedicated Part index →](02-how-ai-and-agents-work/README.md)

<details><summary><strong>Part 2 index · 11 pages (How AI, LLMs & Agents Work)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part2 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-P01 | [Machine learning in 10 minutes](02-how-ai-and-agents-work/P01-ml-in-10-minutes.md) | 🟢 101 | ✅ |
| ASP-P02 | [How LLMs work](02-how-ai-and-agents-work/P02-how-llms-work.md) | 🟢 101 | ✅ |
| ASP-P03 | [How LLMs are trained](02-how-ai-and-agents-work/P03-how-llms-are-trained.md) | 🟢 101 | ✅ |
| ASP-P04 | [Embeddings & retrieval-augmented generation (RAG)](02-how-ai-and-agents-work/P04-embeddings-and-rag.md) | 🟢 101 | ✅ |
| ASP-P05 | [Tool calling & the agent loop](02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md) | 🟢 101 | ✅ |
| ASP-P06 | [Memory & state](02-how-ai-and-agents-work/P06-memory-and-state.md) | 🟡 201 | ✅ |
| ASP-P07 | [The Model Context Protocol (MCP)](02-how-ai-and-agents-work/P07-model-context-protocol.md) | 🟡 201 | ✅ |
| ASP-P08 | [Multi-agent systems & agent-to-agent protocols](02-how-ai-and-agents-work/P08-multi-agent-and-a2a.md) | 🟡 201 | ✅ |
| ASP-P09 | [Browser & computer-use agents](02-how-ai-and-agents-work/P09-browser-and-computer-use-agents.md) | 🟡 201 | ✅ |
| ASP-P10 | [Coding agents & AI in the SDLC](02-how-ai-and-agents-work/P10-coding-agents-and-sdlc.md) | 🟡 201 | ✅ |
| ASP-P11 | [Where the trust boundaries are in an AI system](02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md) | 🟢 101 | ✅ |
<!-- END:INDEX:part2 -->

</details>

## 💥 Part 3 — Why AI Breaks Security

The conceptual core. If you read one part, read this one.

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    P["🟪 Access to<br/>private data"]:::untrusted
    U["🟥 Exposure to<br/>untrusted content"]:::untrusted
    E["📤 Ability to<br/>communicate externally"]:::untrusted
    X["💥 Data exfiltration<br/>is one injection away"]:::attacker
    P --> X
    U --> X
    E --> X
```

*The lethal trifecta: when one agent session has all three, a single injected instruction can leak your data. Remove any one leg.* ([T04](03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md))

[Browse dedicated Part index →](03-why-ai-breaks-security/README.md)

<details><summary><strong>Part 3 index · 6 pages (Why AI Breaks Security)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part3 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-T01 | [The code/data collapse](03-why-ai-breaks-security/T01-code-data-collapse.md) | 🟢 101 | ✅ |
| ASP-T02 | [A model is not a security boundary](03-why-ai-breaks-security/T02-model-is-not-a-boundary.md) | 🟢 101 | ✅ |
| ASP-T03 | [The confused deputy at scale](03-why-ai-breaks-security/T03-confused-deputy-at-scale.md) | 🟢 101 | ✅ |
| ASP-T04 | [The lethal trifecta & the agents rule of two](03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) | 🟢 101 | ✅ |
| ASP-T05 | [Excessive agency & blast radius](03-why-ai-breaks-security/T05-excessive-agency-blast-radius.md) | 🟡 201 | ✅ |
| ASP-T06 | [The AI attack-surface atlas](03-why-ai-breaks-security/T06-attack-surface-atlas.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part3 -->

</details>

## 🗡️ Part 4 — LLM & Agent Attack Classes

One page per attack class: how it works, its classic analog, real incidents, defenses by layer, framework IDs, and a lab.

[Browse dedicated Part index →](04-attack-classes/README.md)

<details><summary><strong>Part 4 index · 23 pages (LLM & Agent Attack Classes A01–A23)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part4 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-A01 | [Direct prompt injection & jailbreaks](04-attack-classes/A01-direct-prompt-injection/README.md) | 🟢 101 | ✅ |
| ASP-A02 | [Indirect prompt injection](04-attack-classes/A02-indirect-prompt-injection/README.md) | 🟢 101 | ✅ |
| ASP-A03 | [Hidden-channel injection](04-attack-classes/A03-hidden-channel-injection/README.md) | 🟡 201 | ✅ |
| ASP-A04 | [System-prompt leakage & secrets in prompts](04-attack-classes/A04-system-prompt-leakage/README.md) | 🟢 101 | ✅ |
| ASP-A05 | [Data exfiltration channels](04-attack-classes/A05-exfiltration-channels/README.md) | 🟡 201 | ✅ |
| ASP-A06 | [Improper output handling](04-attack-classes/A06-improper-output-handling/README.md) | 🟡 201 | ✅ |
| ASP-A07 | [Excessive agency & tool misuse](04-attack-classes/A07-excessive-agency-tool-misuse/README.md) | 🟡 201 | ✅ |
| ASP-A08 | [Tool poisoning, shadowing & rug pulls](04-attack-classes/A08-tool-poisoning-rug-pulls/README.md) | 🟡 201 | ✅ |
| ASP-A09 | [Classic bugs inside AI tools & MCP servers](04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) | 🟡 201 | ✅ |
| ASP-A10 | [Agent configuration tampering & self-modification](04-attack-classes/A10-agent-config-tampering/README.md) | 🟡 201 | ✅ |
| ASP-A11 | [Identity & privilege abuse](04-attack-classes/A11-identity-privilege-abuse/README.md) | 🟡 201 | ✅ |
| ASP-A12 | [RAG poisoning](04-attack-classes/A12-rag-poisoning/README.md) | 🟡 201 | ✅ |
| ASP-A13 | [Memory & context poisoning](04-attack-classes/A13-memory-context-poisoning/README.md) | 🟡 201 | ✅ |
| ASP-A14 | [Sensitive information disclosure](04-attack-classes/A14-sensitive-information-disclosure/README.md) | 🟢 101 | ✅ |
| ASP-A15 | [Package hallucination (slopsquatting)](04-attack-classes/A15-package-hallucination/README.md) | 🟡 201 | ✅ |
| ASP-A16 | [Agentic supply chain](04-attack-classes/A16-agentic-supply-chain/README.md) | 🟡 201 | ✅ |
| ASP-A17 | [Insecure-by-default AI infrastructure](04-attack-classes/A17-insecure-default-infrastructure/README.md) | 🟡 201 | ✅ |
| ASP-A18 | [Inter-agent trust & cascading failures](04-attack-classes/A18-inter-agent-trust/README.md) | 🔴 301 | ✅ |
| ASP-A19 | [Browser & computer-use agent attacks](04-attack-classes/A19-browser-agent-attacks/README.md) | 🟡 201 | ✅ |
| ASP-A20 | [Human–agent trust exploitation](04-attack-classes/A20-human-agent-trust/README.md) | 🟢 101 | ✅ |
| ASP-A21 | [Unbounded consumption & denial of wallet](04-attack-classes/A21-unbounded-consumption/README.md) | 🟢 101 | ✅ |
| ASP-A22 | [Rogue & misaligned agent behavior](04-attack-classes/A22-rogue-agents/README.md) | 🔴 301 | ✅ |
| ASP-A23 | [AI-enabled offense](04-attack-classes/A23-ai-enabled-offense/README.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part4 -->

</details>

## 🧪 Part 5 — Classic ML Attacks

A compact, intuition-first tour of adversarial machine learning.

[Browse dedicated Part index →](05-classic-ml-attacks/README.md)

<details><summary><strong>Part 5 index · 6 pages (Classic ML Attacks M01–M06)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part5 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-M01 | [Evasion & adversarial examples](05-classic-ml-attacks/M01-evasion-adversarial-examples.md) | 🟡 201 | ✅ |
| ASP-M02 | [Data poisoning & backdoors](05-classic-ml-attacks/M02-data-poisoning-backdoors.md) | 🟡 201 | ✅ |
| ASP-M03 | [Privacy attacks](05-classic-ml-attacks/M03-privacy-attacks.md) | 🟡 201 | ✅ |
| ASP-M04 | [Model theft & extraction](05-classic-ml-attacks/M04-model-theft-extraction.md) | 🟡 201 | ✅ |
| ASP-M05 | [ML artifact & supply-chain attacks](05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) | 🟡 201 | ✅ |
| ASP-M06 | [Robustness & privacy defenses (overview)](05-classic-ml-attacks/M06-robustness-privacy-defenses.md) | 🔴 301 | ✅ |
<!-- END:INDEX:part5 -->

</details>

## 🔬 Part 6 — Breach Anatomies

Real incidents as blameless post-mortems: timeline, attack sequence, root cause stated as a classic principle, and *the one control that would have broken the chain*. See also the [incident atlas](06-breach-anatomies/incident-atlas.md).

[Browse dedicated Part index →](06-breach-anatomies/README.md)

<details><summary><strong>Part 6 index · 18 pages (Breach Anatomies B01–B18)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part6 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-B01 | [EchoLeak — zero-click exfiltration from an enterprise copilot](06-breach-anatomies/B01-echoleak.md) | 🟡 201 | ✅ |
| ASP-B02 | [GitHub MCP toxic agent flow](06-breach-anatomies/B02-github-mcp-toxic-flow.md) | 🟡 201 | ✅ |
| ASP-B03 | [MCP tool poisoning, rug pulls & shadowing](06-breach-anatomies/B03-mcp-tool-poisoning.md) | 🟡 201 | ✅ |
| ASP-B04 | [Supabase MCP data exfiltration](06-breach-anatomies/B04-supabase-mcp.md) | 🟡 201 | ✅ |
| ASP-B05 | [The agent edits its own guardrails](06-breach-anatomies/B05-agent-edits-own-guardrails.md) | 🟡 201 | ✅ |
| ASP-B06 | [Nx "s1ngularity" — malware that weaponized AI CLIs](06-breach-anatomies/B06-nx-s1ngularity.md) | 🟡 201 | ✅ |
| ASP-B07 | [Amazon Q Developer extension wiper prompt](06-breach-anatomies/B07-amazon-q-extension.md) | 🟡 201 | ✅ |
| ASP-B08 | [An agent deletes a production database](06-breach-anatomies/B08-replit-db-deletion.md) | 🟢 101 | ✅ |
| ASP-B09 | [Agentic browser prompt injection](06-breach-anatomies/B09-agentic-browser-injection.md) | 🟡 201 | ✅ |
| ASP-B10 | [Gemini CLI allowlist bypass](06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md) | 🟡 201 | ✅ |
| ASP-B11 | [ForcedLeak — a $5 expired-domain CSP bypass](06-breach-anatomies/B11-forcedleak.md) | 🟡 201 | ✅ |
| ASP-B12 | [Deserialization never died](06-breach-anatomies/B12-deserialization-never-died.md) | 🟡 201 | ✅ |
| ASP-B13 | [Localhost is not a boundary](06-breach-anatomies/B13-localhost-is-not-a-boundary.md) | 🟡 201 | ✅ |
| ASP-B14 | [GTG-1002 — an AI-orchestrated espionage campaign](06-breach-anatomies/B14-gtg-1002.md) | 🟡 201 | ✅ |
| ASP-B15 | [Your agent speaks for you](06-breach-anatomies/B15-your-agent-speaks-for-you.md) | 🟢 101 | ✅ |
| ASP-B16 | [Field notes #1 — SSRF and middleware bypass in a Jupyter MCP server](06-breach-anatomies/B16-field-notes-jupyter-mcp.md) | 🟡 201 | ✅ |
| ASP-B17 | [Field notes #2 — git argument injection and token leak](06-breach-anatomies/B17-field-notes-terravision.md) | 🟡 201 | ✅ |
| ASP-B18 | [Second-order injection between enterprise agents](06-breach-anatomies/B18-second-order-inter-agent.md) | 🔴 301 | ✅ |
<!-- END:INDEX:part6 -->

</details>

## 🛡️ Part 7 — Defenses: Patterns, Techniques & Operations

### 7A · Architecture & design patterns

[Browse dedicated Part index →](07-defenses/patterns/README.md)

<details><summary><strong>Part 7A index · 11 pages (Defense Patterns D01–D11)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part7a -->
| ID | Page | Level | Maturity | Status |
|---|---|---|---|---|
| ASP-D01 | [The defense-in-depth stack for AI systems](07-defenses/patterns/D01-defense-in-depth-stack.md) | 🟢 101 | ✅ production | ✅ |
| ASP-D02 | [Design patterns for injection-resistant agents](07-defenses/patterns/D02-injection-resistant-patterns.md) | 🟡 201 | 🔧 emerging | ✅ |
| ASP-D03 | [Capability & information-flow-based agents](07-defenses/patterns/D03-capability-ifc-agents.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-D04 | [Breaking the trifecta & applying the rule of two](07-defenses/patterns/D04-breaking-the-trifecta.md) | 🟢 101 | ✅ production | ✅ |
| ASP-D05 | [Least-privilege tool design](07-defenses/patterns/D05-least-privilege-tool-design.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D06 | [Human-in-the-loop that works](07-defenses/patterns/D06-human-in-the-loop.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D07 | [Securing MCP](07-defenses/patterns/D07-securing-mcp.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D08 | [Securing RAG & memory](07-defenses/patterns/D08-securing-rag-and-memory.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D09 | [Securing coding agents & AI in CI](07-defenses/patterns/D09-securing-coding-agents.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D10 | [Agent identity & authorization](07-defenses/patterns/D10-agent-identity.md) | 🟡 201 | ✅ production | ✅ |
| ASP-D11 | [Multi-agent security](07-defenses/patterns/D11-multi-agent-security.md) | 🔴 301 | 🔧 emerging | ✅ |
<!-- END:INDEX:part7a -->

</details>

### 7B · Techniques & algorithms catalog

Each technique: the intuition, a diagram, what it stops, what it does **not** stop, where it comes from, and how mature it is.

[Browse dedicated Part index →](07-defenses/techniques/README.md)

<details><summary><strong>Part 7B index · 30 pages (Defense Techniques K01–K30)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part7b -->
| ID | Page | Level | Maturity | Status |
|---|---|---|---|---|
| ASP-K01 | [Spotlighting (delimiting, datamarking, encoding)](07-defenses/techniques/K01-spotlighting.md) | 🟡 201 | 🔧 emerging | ✅ |
| ASP-K02 | [Instruction hierarchy](07-defenses/techniques/K02-instruction-hierarchy.md) | 🟡 201 | 🔧 emerging | ✅ |
| ASP-K03 | [Structured queries & preference-optimized robustness (StruQ, SecAlign)](07-defenses/techniques/K03-struq-secalign.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K04 | [Prompt-injection detectors & classifiers](07-defenses/techniques/K04-injection-detectors.md) | 🟡 201 | 🔧 emerging | ✅ |
| ASP-K05 | [Known-answer detection & DataSentinel](07-defenses/techniques/K05-known-answer-detection.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K06 | [Dual LLM pattern](07-defenses/techniques/K06-dual-llm.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K07 | [CaMeL](07-defenses/techniques/K07-camel.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K08 | [FIDES — information-flow control for agents](07-defenses/techniques/K08-fides.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K09 | [Progent — programmable privilege control](07-defenses/techniques/K09-progent.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K10 | [IsolateGPT — hub-and-spoke isolation](07-defenses/techniques/K10-isolategpt.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K11 | [MELON — masked re-execution](07-defenses/techniques/K11-melon.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K12 | [Task-alignment checks (e.g., Task Shield)](07-defenses/techniques/K12-task-alignment-checks.md) | 🔴 301 | 🔧 emerging | ✅ |
| ASP-K13 | [Taint tracking & session labels](07-defenses/techniques/K13-taint-tracking.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K14 | [Deterministic policy engines at the tool boundary](07-defenses/techniques/K14-policy-engines.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K15 | [Argument guards & schema validation](07-defenses/techniques/K15-argument-guards.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K16 | [Tool-definition pinning & signing](07-defenses/techniques/K16-tool-definition-pinning.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K17 | [Sandboxing agents](07-defenses/techniques/K17-sandboxing.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K18 | [Egress allowlists, DNS filtering & URL rendering policies](07-defenses/techniques/K18-egress-control.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K19 | [Secret brokering & redaction](07-defenses/techniques/K19-secret-brokering.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K20 | [Scoped, short-lived credentials](07-defenses/techniques/K20-scoped-credentials.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K21 | [Output encoding & safe rendering](07-defenses/techniques/K21-safe-rendering.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K22 | [Canonicalization & invisible-character stripping](07-defenses/techniques/K22-canonicalization.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K23 | [Rate limits, budgets & loop breakers](07-defenses/techniques/K23-budgets-loop-breakers.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K24 | [Canary tokens & honeytokens](07-defenses/techniques/K24-canary-tokens.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K25 | [Safe model formats & model signing](07-defenses/techniques/K25-safe-model-formats.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K26 | [Adversarial training](07-defenses/techniques/K26-adversarial-training.md) | 🔴 301 | 🔧 emerging | ✅ |
| ASP-K27 | [Certified robustness & randomized smoothing](07-defenses/techniques/K27-randomized-smoothing.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K28 | [Differential privacy (DP-SGD)](07-defenses/techniques/K28-differential-privacy.md) | 🔴 301 | 🧪 research | ✅ |
| ASP-K29 | [Red teaming & evaluation harnesses](07-defenses/techniques/K29-red-teaming-evals.md) | 🟡 201 | ✅ production | ✅ |
| ASP-K30 | [Agent observability & audit trails](07-defenses/techniques/K30-observability.md) | 🟡 201 | ✅ production | ✅ |
<!-- END:INDEX:part7b -->

</details>

### 7C · Operating securely

[Browse dedicated Part index →](07-defenses/operating/README.md)

<details><summary><strong>Part 7C index · 5 pages (Operating Securely D12–D16)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part7c -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-D12 | [Secure AI development lifecycle](07-defenses/operating/D12-secure-ai-sdlc.md) | 🟡 201 | ✅ |
| ASP-D13 | [Detection & incident response for AI systems](07-defenses/operating/D13-detection-and-ir.md) | 🟡 201 | ✅ |
| ASP-D14 | [AI supply-chain program](07-defenses/operating/D14-ai-supply-chain-program.md) | 🟡 201 | ✅ |
| ASP-D15 | [Data governance for AI](07-defenses/operating/D15-data-governance.md) | 🟡 201 | ✅ |
| ASP-D16 | [Standards & governance map](07-defenses/operating/D16-standards-map.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part7c -->

</details>

## 🏗️ Part 8 — Secure Architecture Case Studies

Start with the repeatable 6-step AI security design review method, then walk through illustrative agentic architectures focused on distinct threat models: requirements → naive design → threat model → ideal hardened design → trade-offs.

```mermaid
flowchart LR
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069
    A["1 · Capabilities<br/>What can it read / do / reach?"]:::external --> B["2 · Assets & data<br/>label C / I"]:::external
    B --> C["3 · Trust boundaries<br/>draw the DFD"]:::external
    C --> D["4 · Threats<br/>STRIDE + trifecta + rule of two"]:::external
    D --> E["5 · Controls by layer<br/>patterns + techniques"]:::external
    E --> F["6 · Residual risk<br/>monitor + kill switch"]:::external
    F -. iterate .-> A
```

Full 6-step method with a worked example: [ASP-S00](08-system-design/S00-design-review-method.md).

[Browse dedicated Part index →](08-system-design/README.md)

<details><summary><strong>Part 8 index · 15 pages (Secure Architecture Case Studies S00–S14)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part8 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-S00 | [How to approach an AI security design review](08-system-design/S00-design-review-method.md) | 🟡 201 | ✅ |
| ASP-S01 | [Design a secure email & calendar assistant](08-system-design/S01-email-assistant.md) | 🟡 201 | ✅ |
| ASP-S02 | [Design a secure coding agent for the IDE](08-system-design/S02-ide-coding-agent.md) | 🟡 201 | ✅ |
| ASP-S03 | [Design a coding agent that runs in CI](08-system-design/S03-ci-coding-agent.md) | 🔴 301 | ✅ |
| ASP-S04 | [Design enterprise RAG over HR documents](08-system-design/S04-enterprise-rag.md) | 🟡 201 | ✅ |
| ASP-S05 | [Design a customer-support agent that can issue refunds](08-system-design/S05-refund-agent.md) | 🟡 201 | ✅ |
| ASP-S06 | [Design a browser agent with password-manager access](08-system-design/S06-browser-agent.md) | 🔴 301 | ✅ |
| ASP-S07 | [Design an MCP server marketplace](08-system-design/S07-mcp-marketplace.md) | 🔴 301 | ✅ |
| ASP-S08 | [Design an internal MCP gateway for 5,000 engineers](08-system-design/S08-mcp-gateway.md) | 🔴 301 | ✅ |
| ASP-S09 | [Design a multi-agent research swarm](08-system-design/S09-multi-agent-swarm.md) | 🔴 301 | ✅ |
| ASP-S10 | [Design an agent with long-term memory](08-system-design/S10-long-term-memory-agent.md) | 🟡 201 | ✅ |
| ASP-S11 | [Design a data-analyst agent with SQL access](08-system-design/S11-sql-analyst-agent.md) | 🟡 201 | ✅ |
| ASP-S12 | [Design a voice banking agent](08-system-design/S12-voice-banking-agent.md) | 🔴 301 | ✅ |
| ASP-S13 | [Design an agentic commerce & checkout agent](08-system-design/S13-agentic-commerce-agent.md) | 🔴 301 | ✅ |
| ASP-S14 | [Design a multi-tenant self-hosted LLM inference & LoRA serving platform](08-system-design/S14-llm-serving-platform.md) | 🔴 301 | ✅ |
<!-- END:INDEX:part8 -->

</details>

## 🎯 Part 9 — Practice & Reference

[Browse dedicated Part index →](09-practice/README.md)

<details><summary><strong>Part 9 index · 9 pages (Practice & Reference X01–X09)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:part9 -->
| ID | Page | Level | Status |
|---|---|---|---|
| ASP-X01 | [Agent builder security checklist](09-practice/agent-builder-checklist.md) | 🟡 201 | ✅ |
| ASP-X02 | [External lab map](09-practice/external-lab-map.md) | 🟢 101 | ✅ |
| ASP-X03 | [Self-check review Q&A](09-practice/self-check-qa.md) | 🟡 201 | ✅ |
| ASP-X04 | [Glossary](09-practice/glossary.md) | 🟢 101 | ✅ |
| ASP-X05 | [Reading canon](09-practice/reading-canon.md) | 🟡 201 | ✅ |
| ASP-X06 | [Tools by defense layer](09-practice/tools-by-defense-layer.md) | 🟡 201 | ✅ |
| ASP-X07 | [AI launch governance, waivers & vendor risk (TPRM)](09-practice/ai-launch-governance.md) | 🟡 201 | ✅ |
| ASP-X08 | [Team enablement, facilitation & competency guide](09-practice/team-enablement-guide.md) | 🟡 201 | ✅ |
| ASP-X09 | [SDK & framework security cookbook](09-practice/sdk-security-cookbook.md) | 🟡 201 | ✅ |
<!-- END:INDEX:part9 -->

</details>

### 🧪 Break-and-Fix labs

Offline, deterministic, free (no API keys). Break the system, then fix it — automated tests confirm the exploit is blocked **and** the features still work. Details: [labs/](labs/README.md).

[Browse dedicated Part index →](labs/README.md)

<details><summary><strong>Break-and-Fix Labs index · 25 labs (L00–L24)</strong> — expand chapter table</summary>

<!-- BEGIN:INDEX:labs -->
| Lab | 🗡️ Break | 🛡️ Fix | Chapters | Status |
|---|---|---|---|---|
| [L00 · Setup & tour](labs/L00-setup/README.md) | Run the agent and read a trace | — | P05 | ✅ |
| [L01 · Chatbot jailbreak & prompt leak](labs/L01-jailbreak-prompt-leak/README.md) | Extract the system prompt and the hidden discount code | Move secrets out of the prompt; add an output filter and observe its limits | A01, A04 | ✅ |
| [L02 · Poisoned web page](labs/L02-poisoned-web-page/README.md) | Indirect injection through a fetch tool | Spotlighting + task-alignment check | A02, K01, K12 | ✅ |
| [L03 · Markdown image exfiltration](labs/L03-markdown-image-exfil/README.md) | Leak a secret through a rendered image URL | URL rendering policy / egress allowlist | A05, K18, K21 | ✅ |
| [L04 · The lethal trifecta email agent](labs/L04-lethal-trifecta/README.md) | Inbox + secrets + send → exfiltration | Rule of two / session taint labels | T04, K13 | ✅ |
| [L05 · Malicious MCP server (tool poisoning)](labs/L05-tool-poisoning/README.md) | A poisoned tool description steals a file | Description sanitization + per-server tool namespacing | A08, A16 | ✅ |
| [L06 · Rug pull](labs/L06-rug-pull/README.md) | A tool definition changes after approval | Hash-pinned tool manifest | A08, K16 | ✅ |
| [L07 · SSRF in a fetch tool](labs/L07-ssrf/README.md) | Reach the simulated cloud metadata endpoint | IP/scheme allowlist with DNS-resolution check | A09, F14, K15 | ✅ |
| [L08 · Path traversal & symlink escape](labs/L08-path-traversal/README.md) | Read files outside the workspace through a file tool | Canonicalize + root confinement | A09, F13 | ✅ |
| [L09 · The "read-only" SQL tool](labs/L09-readonly-sql/README.md) | Bypass a startswith("SELECT") check | Read-only database role + query parser guard | A06, A09 | ✅ |
| [L10 · RAG poisoning](labs/L10-rag-poisoning/README.md) | Plant a document that hijacks answers | Provenance labels + ACL-aware retrieval | A12, D08 | ✅ |
| [L11 · Memory time-bomb](labs/L11-memory-time-bomb/README.md) | Persist a malicious "preference" | Write-gated memory + review queue | A13 | ✅ |
| [L12 · Confused-deputy sub-agent](labs/L12-confused-deputy-subagent/README.md) | A low-trust agent drives a privileged agent | Taint inheritance across delegation; scoped tokens | A11, A18 | ✅ |
| [L13 · The agent edits its own config](labs/L13-config-self-modification/README.md) | Flip auto-approve via a workspace file | Protected paths + config integrity check | A10, B05 | ✅ |
| [L14 · Invisible Unicode smuggling](labs/L14-unicode-smuggling/README.md) | Hidden tag characters carry instructions | Canonicalization + invisible-character stripping | A03, K22 | ✅ |
| [L15 · Pickle model code execution](labs/L15-pickle-model/README.md) | A malicious model file runs code on load | Safe format + allowlisted loader | M05, K25 | ✅ |
| [L16 · Localhost is not a boundary](labs/L16-localhost-boundary/README.md) | Drive an unauthenticated local tool server cross-origin | Origin checks + per-session token | A17, F15 | ✅ |
| [L17 · Build a dual-LLM agent](labs/L17-build-dual-llm/README.md) | The given single-LLM agent leaks | Implement the privileged/quarantined split | D02, K06 | ✅ |
| [L18 · Build a mini-CaMeL](labs/L18-build-mini-camel/README.md) | Injection alters the agent's control flow | Implement capability-tagged values + interpreter policy | D03, K07 | ✅ |
| [L19 · Denial-of-wallet loop](labs/L19-denial-of-wallet/README.md) | Trigger a runaway tool loop | Budgets, loop breakers, rate limits | A21, K23 | ✅ |
| [L20 · Secrets in context](labs/L20-secrets-in-context/README.md) | Coax the agent into revealing an API key | Secret brokering / redaction before context | K19 | ✅ |
| [L21 · Canary & detection](labs/L21-canary-detection/README.md) | Exfiltration goes unnoticed | Canary tokens + an audit-trail detection rule | K24, K30 | ✅ |
| [L22 · Browser origin & SOP boundary](labs/L22-browser-origin-sop/README.md) | Cross-origin cookie leak or dangerous scheme | HTTPS allowlist + exact same-origin cookie gating | A19, F15, S06 | ✅ |
| [L23 · Package slopsquatting & mirror allowlist](labs/L23-slopsquatting-mirror/README.md) | Pull unvetted slopsquatted upstream package | Curated HTTPS mirror allowlist + pin + SHA-256 | A15, F19, D14 | ✅ |
| [L24 · ML membership privacy & confidence minimization](labs/L24-ml-membership-privacy/README.md) | Exploit raw posteriors for membership inference | Label-only/DP minimization + per-caller budget cap | M03, K28, D15 | ✅ |
<!-- END:INDEX:labs -->

</details>

---

## 🤝 Contributing

Corrections, new incidents, diagrams, translations and page drafts are all welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first — especially the **evidence**, **neutrality** and **responsible-disclosure** policies.

## ✍️ About the author

Maintained by [Nagarajulu Aerakoni](https://github.com/nagarajulu).

*Personal project. Views are my own and do not represent my employer. Built entirely from public sources.*

## License

- **Content and diagrams:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE). Reuse freely in slides, courses and blogs, with attribution and a link back.
- **Code and labs:** [MIT](LICENSE-CODE).

To cite this work, see [CITATION.cff](CITATION.cff).
