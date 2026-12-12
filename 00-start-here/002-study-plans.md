<!-- asp:meta id=002 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Study plans

> **ASP-002** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Pick the track that matches your role and calendar. Every track mixes **why systems fail** (principles and breaches) with **how to verify or build defenses** (labs and design reviews).

## 🧠 Everyday analogy

Trying to read a 150-chapter reference book straight through before touching any exercise is like reading an entire cookbook before boiling water. Use the tracks below like curated menus for your specific goal.

## The picture

```mermaid
flowchart TB
    classDef start fill:#ddf4ff,stroke:#0969da,color:#0a3069
    classDef fast fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef build fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef deep fill:#fbefff,stroke:#8250df,color:#512a97

    Q["What is your goal?"]:::start
    Q -->|"Refresh classic security"| A["Track A · 2–3 days (~4–5 hrs)<br/>Part 1 core + F22 + T01/T04"]:::fast
    Q -->|"Big picture, no background"| B["Track B · ~1 week (~3.5 hrs)<br/>101-only concepts + A01/A02 + B08/B15"]:::fast
    Q -->|"Build safer AI agents"| C["Track C · 6–8 weeks (~4–5 hrs/wk)<br/>Core Prereqs + Attacks + Part 7 + Core Labs"]:::build
    Q -->|"Design & review systems"| D["Track D · 2–4 weeks (~6–8 hrs/wk)<br/>All Parts 4–8 + 25 Labs + Q&A"]:::deep
    Q -->|"Exec / EM / GRC"| E["Track E · ~1 day (~4–6 hrs)<br/>T02/T04 + S00 + D12–D16 + X01/X07/X08"]:::fast
    Q -->|"Customer FDE / SA delivery"| F["Track F · ~1 week (~5–7 hrs)<br/>S00 + D06/D10/D12–D16 + K29 + S04–S13 + X07"]:::build
```

Pick one track and check off chapters as you go; every track matches the summary table on the [home page](../README.md#-study-guide) and converges on deterministic controls in Part 3 and Part 7.

## How it works

### Track A · Security fundamentals refresher (2–3 days, ~4–5 hrs total)

For software engineers or AI builders who want a crisp refresher on core security concepts in strict prerequisite order (`101` vocabulary and boundaries before `201` authorization models and reference monitors).

- [ ] **Step 1 — Core `101` Vocabulary & Principles (~2 hrs):** [F01 · Vocabulary](../01-security-fundamentals/F01-security-vocabulary.md), [F02 · CVE/CWE](../01-security-fundamentals/F02-vulnerability-ecosystem.md), [F03 · CIA & AAA](../01-security-fundamentals/F03-cia-aaa.md), [F04 · Trust boundaries & DFDs](../01-security-fundamentals/F04-trust-boundaries-dfd.md), [F06 · Secure design principles](../01-security-fundamentals/F06-secure-design-principles.md)
- [ ] **Step 2 — Identity, Confused Deputy & Injection (`101`, ~1 hr):** [F07 · Authentication](../01-security-fundamentals/F07-authentication.md), [F10 · Least privilege & confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md), [F12 · Injection family tree](../01-security-fundamentals/F12-injection-family-tree.md), [F18 · Crypto & secrets](../01-security-fundamentals/F18-crypto-secrets.md), [F20 · Logging & IR](../01-security-fundamentals/F20-logging-detection-ir.md)
- [ ] **Step 3 — `201` Threat Modeling & Access Control (~1.5 hrs):** [F05 · Threat modeling](../01-security-fundamentals/F05-threat-modeling.md), [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md), [F09 · OAuth 2.x & OIDC](../01-security-fundamentals/F09-oauth-oidc.md), [F11 · Reference monitors & TOCTOU](../01-security-fundamentals/F11-reference-monitors-toctou.md)
- [ ] **Step 4 — Bridge into AI (`~30 min`):** [F22 · Fundamentals → AI cheat sheet](../01-security-fundamentals/F22-fundamentals-to-ai-cheatsheet.md), [T01 · Code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md), [T04 · Lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md), and [X03 · Self-check Q&A](../09-practice/self-check-qa.md)

### Track B · Curious reader / no background (~1 week, ~30 min/day, ~3.5 hrs total)

Zero security or ML background required — every chapter in this core path is `🟢 101` (no `201`/`301` prerequisites skipped). Understand how LLMs work, why agents fail, core attack classes, and `101` breach anatomies cleanly.

- [ ] Day 1: [003 · The whole field in one picture](003-the-whole-field.md) + [P01 · ML in 10 minutes](../02-how-ai-and-agents-work/P01-ml-in-10-minutes.md) + [P02 · How LLMs work](../02-how-ai-and-agents-work/P02-how-llms-work.md) + [P11 · Trust boundaries](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)
- [ ] Day 2: [P05 · Tool calling & agent loop](../02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md) + [F01 · Security vocabulary](../01-security-fundamentals/F01-security-vocabulary.md) + [F03 · CIA & AAA](../01-security-fundamentals/F03-cia-aaa.md) + [F04 · Trust boundaries & DFDs](../01-security-fundamentals/F04-trust-boundaries-dfd.md)
- [ ] Day 3: [F06 · Secure design principles](../01-security-fundamentals/F06-secure-design-principles.md) + [F10 · Confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md) + [F12 · Injection family tree](../01-security-fundamentals/F12-injection-family-tree.md) + [F18 · Crypto & secrets](../01-security-fundamentals/F18-crypto-secrets.md)
- [ ] Day 4: [T01 · Code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md) + [T02 · Model is not a boundary](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md) + [T03 · Confused deputy at scale](../03-why-ai-breaks-security/T03-confused-deputy-at-scale.md) + [T04 · The lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)
- [ ] Day 5: [A01 · Direct prompt injection](../04-attack-classes/A01-direct-prompt-injection/README.md) + [A02 · Indirect prompt injection](../04-attack-classes/A02-indirect-prompt-injection/README.md) + [A04 · System-prompt leakage](../04-attack-classes/A04-system-prompt-leakage/README.md) + run guided setup [L00 · Tour](../labs/L00-setup/README.md) (`zero API keys`)
- [ ] Day 6: [A14 · Info disclosure](../04-attack-classes/A14-sensitive-information-disclosure/README.md) + [A20 · Human–agent trust](../04-attack-classes/A20-human-agent-trust/README.md) + [D01 · Defense-in-depth stack](../07-defenses/patterns/D01-defense-in-depth-stack.md) + [D04 · Breaking the trifecta](../07-defenses/patterns/D04-breaking-the-trifecta.md)
- [ ] Day 7: [B08 · Replit DB deletion](../06-breach-anatomies/B08-replit-db-deletion.md) + [B15 · Your agent speaks for you](../06-breach-anatomies/B15-your-agent-speaks-for-you.md) + [F22 · Cheat sheet](../01-security-fundamentals/F22-fundamentals-to-ai-cheatsheet.md)
- [ ] **Optional `🟡 201` follow-on previews** *(after skimming [P04](../02-how-ai-and-agents-work/P04-embeddings-and-rag.md), [P07](../02-how-ai-and-agents-work/P07-model-context-protocol.md), [F11](../01-security-fundamentals/F11-reference-monitors-toctou.md))*: [B01 · EchoLeak](../06-breach-anatomies/B01-echoleak.md), [B02 · GitHub MCP](../06-breach-anatomies/B02-github-mcp-toxic-flow.md), [B05 · Guardrails](../06-breach-anatomies/B05-agent-edits-own-guardrails.md), and [`[P0]` Day-1 Must-Ship checklist](../09-practice/agent-builder-checklist.md#p0-day-1-must-ship).

### Track C · Engineer building AI apps & agents (6–8 weeks, ~4–5 hrs/week)

Hands-on path for software engineers shipping tool-using agents, RAG apps, or MCP servers — ordered strictly from `101` prerequisites (`F04`, `F07`, `F10`, `F12`, `F18`, `F20`) before `201` mechanics (`F08`, `F09`, `F11`, `P07`) at a realistic pace (`<= 20 min/chapter`, `20–30 min/lab`):

- [ ] **Weeks 1–2 — Prereqs & AI Mechanics (~8–9 hrs total):** First complete `101` fundamentals (`F04`, `F07`, `F10`, `F12`, `F18`, `F20`) + AI foundations (`P02`, `P04`, `P05`, `P11`); then layer `201` protocols & boundaries (`F08`, `F09`, `F11`, `F13`, `F14`, `F16`, `P07`). *(Optional deep-dives: `F15`, `F17`.)*
- [ ] **Weeks 3–4 — Failure Modes & Core Labs (~8 hrs total):** `T01`–`T04`, `D01`, `D04`, plus complete [L00](../labs/L00-setup/README.md), [L01](../labs/L01-jailbreak-prompt-leak/README.md), [L02](../labs/L02-poisoned-web-page/README.md), [L03](../labs/L03-markdown-image-exfil/README.md), and [L04](../labs/L04-lethal-trifecta/README.md) (`--stage defend`)
- [ ] **Weeks 5–6 — Core Attacks, Breaches & Defenses (~8–9 hrs total):** Core attack/breach set (`A01`–`A02`, `A05`–`A10`, `B01`–`B05`), Part 7 patterns (`D02`, `D05`–`D09`), `X09 · SDK cookbook`, and [004 · The Rosetta Stone](004-rosetta-stone-crosswalk.md). *(Optional deep-dives: `A03`, `A04`, `A11`, `A12`, `D10`.)*
- [ ] **Weeks 7–8 — Harden Your Production App (~8 hrs total):** Complete 5 role-relevant labs matching your stack (`e.g. L05, L07, L08, L09, L13, L16, L22, or L23`) *(plus optional labs `L10`–`L24`)*, run [S00 · Design review method](../08-system-design/S00-design-review-method.md) on your product (`plus S14 if self-hosting weights`), and gate PRs with [Agent builder checklist](../09-practice/agent-builder-checklist.md)

> [!TIP]
> **Engineering Managers & Tech Leads (`X08` Team Enablement):** Run this track with your squad using the 4-week study-group syllabus, 45-min lunch-and-learn demo, 30/60/90 onboarding path, and tabletop drills in [X08 · Team enablement, facilitation & competency guide](../09-practice/team-enablement-guide.md).

### Track D · Security engineer / architecture design review (2–4 weeks, ~6–8 hrs/week)

Deep path for AppSec, SecOps, and Security Architects covering full attacks, breaches, Part 7 controls, architecture reviews, and all 25 labs.

- [ ] **Phase 1 — Mental Models, Threats & Frameworks:** [F23 · Post-quantum cryptography & AI](../01-security-fundamentals/F23-post-quantum-cryptography.md), `P07`, `P08`, `P11`, `T01`–`T06`, [004 · Rosetta Stone](004-rosetta-stone-crosswalk.md)
- [ ] **Phase 2 — Full Attack Surface & Flagship Breaches:** `Part 4` (`A01`–`A23`), `Part 5` (`M01`–`M06`), all `Part 6` (`B01`–`B18`) + [Incident Atlas](../06-breach-anatomies/incident-atlas.md)
- [ ] **Phase 3 — Defense Engineering & Architecture Reviews:** `Part 7` (`D01`–`D16` + techniques `K01`–`K30`), [S00 · Design review method](../08-system-design/S00-design-review-method.md), and all 14 case studies in [Part 8](../08-system-design/README.md) (`S01`–`S14`)
- [ ] **Phase 4 — Lab Verification & Scenario Drills:** Pass Stage 2 (`--stage defend`) across all `L01`–`L24`, and drill [Self-check Q&A](../09-practice/self-check-qa.md) + [Glossary](../09-practice/glossary.md)

### Track E · Technical leader, Engineering Manager & GRC (~1 day, ~4–6 hrs total)

Focused on organizational accountability, team operational enablement (`X08`), regulatory deadlines, risk waivers, and launch governance:

- [ ] **Session 1 — Core Security Premise (~45 min):** Read [T02 · Model is not a boundary](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md), [T04 · The lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md), and [S00 · Design review method](../08-system-design/S00-design-review-method.md) *(overview & Day-1 -> Day-90 rollout table)*
- [ ] **Session 2 — Real Breaches & Liability (~1 hr):** Read [B01 · EchoLeak](../06-breach-anatomies/B01-echoleak.md), [B04 · Supabase MCP](../06-breach-anatomies/B04-supabase-mcp.md), [B08 · Replit DB deletion](../06-breach-anatomies/B08-replit-db-deletion.md), [B15 · Your agent speaks for you](../06-breach-anatomies/B15-your-agent-speaks-for-you.md), scan [Incident Atlas](../06-breach-anatomies/incident-atlas.md), and skim flagship cases ([S04](../08-system-design/S04-enterprise-rag.md), [S05](../08-system-design/S05-refund-agent.md), [S12](../08-system-design/S12-voice-banking-agent.md))
- [ ] **Session 3 — Operating Program, PQC & Regulations (~2 hrs):** Review `D12`–`D16` ([SDLC/RACI](../07-defenses/operating/D12-secure-ai-sdlc.md), [IR/reporting clocks](../07-defenses/operating/D13-detection-and-ir.md), [Shadow AI/supply chain](../07-defenses/operating/D14-ai-supply-chain-program.md), [ZDR/topology/privacy](../07-defenses/operating/D15-data-governance.md), [EU AI Act & standards map](../07-defenses/operating/D16-standards-map.md)), [F23 · Post-quantum transition (`2030/2035`)](../01-security-fundamentals/F23-post-quantum-cryptography.md), and [004 · Rosetta Stone](004-rosetta-stone-crosswalk.md)
- [ ] **Session 4 — Launch Gates & Team Operational Rollout (~1 hr):** Separate GRC governance ([`X01` checklist](../09-practice/agent-builder-checklist.md), [`X07` Launch Gate, Waivers & TPRM](../09-practice/ai-launch-governance.md)) from **EM team adoption** ([`X08` Team Enablement Guide](../09-practice/team-enablement-guide.md) study group, drills, 30/60/90 onboarding, & leveling calibration)

### Track F · Forward Deployed Engineer (FDE) / Solutions Architect (~1 week, ~5–7 hrs total)

Built for field engineers embedding into customer VPCs, brownfield identity systems, data warehouses, and regulated launch reviews (`complete prerequisite design-review method S00 + operational governance D12/D13/D06/K29 before customer X07 LRR`):

- [ ] **Day 1 — Rapid Threat Framing & Design Method (~1 hr):** [S00 · Design review method](../08-system-design/S00-design-review-method.md), [P04 · RAG](../02-how-ai-and-agents-work/P04-embeddings-and-rag.md), [P07 · MCP](../02-how-ai-and-agents-work/P07-model-context-protocol.md), [P11 · Trust boundaries](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md), [T04 · Lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)
- [ ] **Days 2–3 — Topology, Identity, HITL & Governance (`D06, D10, D12–D16, K29`, ~2 hrs):** [D06 · Human-in-the-loop](../07-defenses/patterns/D06-human-in-the-loop.md), [D10 · Brownfield identity bridge](../07-defenses/patterns/D10-agent-identity.md), [D12 · AI SDLC & materiality](../07-defenses/operating/D12-secure-ai-sdlc.md), [D13 · Kill switches & IR](../07-defenses/operating/D13-detection-and-ir.md), [D15 · ZDR, PrivateLink & 4-Topology Matrix](../07-defenses/operating/D15-data-governance.md), [D16 · Shared responsibility & verticals](../07-defenses/operating/D16-standards-map.md), [K29 · Red teaming & evals](../07-defenses/techniques/K29-red-teaming-evals.md)
- [ ] **Days 4–5 — Customer Case Patterns (~2 hrs):** [S04 · Enterprise RAG ACLs](../08-system-design/S04-enterprise-rag.md), [S05 · Brownfield refund BFF](../08-system-design/S05-refund-agent.md), [S08 · Enterprise MCP gateway](../08-system-design/S08-mcp-gateway.md), [S11 · Cloud data warehouses](../08-system-design/S11-sql-analyst-agent.md), [S12 · Voice banking](../08-system-design/S12-voice-banking-agent.md), [S13 · Agentic commerce](../08-system-design/S13-agentic-commerce-agent.md) *(plus [S14 · Self-hosted LLM serving](../08-system-design/S14-llm-serving-platform.md) for VPC clusters)*
- [ ] **Day 6–7 — Launch Evidence & Customer Labs (~1–2 hrs):** Configure [`X01` Day-1 `[P0]`](../09-practice/agent-builder-checklist.md#p0-day-1-must-ship) + [`X07` LRR, TPRM & waivers](../09-practice/ai-launch-governance.md), and run offline labs [`L04`](../labs/L04-lethal-trifecta/README.md), [`L09`](../labs/L09-readonly-sql/README.md), [`L10`](../labs/L10-rag-poisoning/README.md)

## 🔁 Classic analog · 🤖 Why tracks work better than reading linearly

Just like `system-design-primer` provides 1-week, 1-month, and 3-month study schedules, security skills stick best when concepts are paired immediately with a concrete breach and a hands-on lab.

## Common misconceptions

- **Misconception:** You must read all 22 fundamentals pages before running a lab. **Correction:** You can run `L00` and `L04` on Day 1 — doing the Break stage makes the fundamentals click immediately.
- **Misconception:** Once you pass a lab with `ToyLLM`, real LLMs behave identically. **Correction:** Real LLMs are probabilistic (`T02`); always review why deterministic controls outside the model are required.

## ✅ Check yourself

<details><summary>Question 1: Which pages should an engineer shipping an MCP integration read first?</summary>

Start with `P07` (MCP architecture & authorization spec), `P11` (canonical agent DFD), `T04` (lethal trifecta), `B02` (GitHub MCP toxic flow), `B03` (tool poisoning & rug pulls), and complete Lab `L04`.

</details>

<details><summary>Question 2: Where should a non-security developer start if classic security terms like "confused deputy" or "CVE" feel fuzzy?</summary>

Start with Track A (`F01`, `F02`, `F03`, `F06`, `F10`, `F12`) before diving into agentic breaches.

</details>

<details><summary>Question 3: How should you practice preparing for an AI security architecture review?</summary>

Internalize the 6-step method in `ASP-S00`, walk through the breach anatomies to see which classic principles failed, and practice drawing naive vs. hardened DFDs on blank paper before checking solutions.

</details>

## Further reading

- [How to use this primer](001-how-to-use.md)
- [The whole field in one picture](003-the-whole-field.md)
- [S00 · How to approach an AI security design review](../08-system-design/S00-design-review-method.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: 001 · How to use this primer](001-how-to-use.md) · [📚 Part 0](README.md) · [Next: 003 · The whole field in one picture ➡](003-the-whole-field.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
