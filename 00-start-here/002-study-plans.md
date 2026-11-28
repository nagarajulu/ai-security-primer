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
    Q -->|"Refresh classic security"| R["Track A · 2-3 days<br/>Part 1 + L00"]:::fast
    Q -->|"Big picture in a hurry"| C["Track B · 1 week<br/>Core mental models + 4 breaches"]:::fast
    Q -->|"Build safer AI agents"| B["Track C · 1 month<br/>AI internals + attacks + labs + checklist"]:::build
    Q -->|"Design & review agent systems"| I["Track D · 2-4 weeks<br/>Design method + breaches + crosswalk"]:::deep
```

Pick one track and check off chapters as you go; every track meets at the same defense principles in Part 3 and Part 7.

## How it works

### Track A · Security fundamentals refresher (2–3 days)

For software engineers or AI builders who want a crisp refresher on core security concepts without wading through jargon.

- [ ] [F01 · Security vocabulary](../01-security-fundamentals/F01-security-vocabulary.md)
- [ ] [F02 · The vulnerability ecosystem](../01-security-fundamentals/F02-vulnerability-ecosystem.md)
- [ ] [F03 · CIA triad, AAA & friends](../01-security-fundamentals/F03-cia-aaa.md)
- [ ] [F04 · Trust boundaries & data-flow diagrams](../01-security-fundamentals/F04-trust-boundaries-dfd.md)
- [ ] [F05 · Threat modeling](../01-security-fundamentals/F05-threat-modeling.md)
- [ ] [F06 · Secure design principles](../01-security-fundamentals/F06-secure-design-principles.md)
- [ ] [F07 · Authentication](../01-security-fundamentals/F07-authentication.md) & [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md)
- [ ] [F09 · OAuth 2.x & OIDC](../01-security-fundamentals/F09-oauth-oidc.md)
- [ ] [F10 · Least privilege & the confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md)
- [ ] [F11 · Reference monitors & TOCTOU](../01-security-fundamentals/F11-reference-monitors-toctou.md)
- [ ] [F12 · The injection family tree](../01-security-fundamentals/F12-injection-family-tree.md)
- [ ] Bridge into AI: [T01 · Code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md) & [T04 · Lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)

### Track B · Curious reader / executive overview (~1 week, 30 min/day)

No security or ML background required. Understand why AI agents get hacked and what real breaches look like.

- [ ] Day 1: [003 · The whole field in one picture](003-the-whole-field.md) + [P02 · How LLMs work](../02-how-ai-and-agents-work/P02-how-llms-work.md)
- [ ] Day 2: [F03 · CIA triad](../01-security-fundamentals/F03-cia-aaa.md) + [F10 · Confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md)
- [ ] Day 3: [T01 · Code/data collapse](../03-why-ai-breaks-security/T01-code-data-collapse.md) + [T02 · Model is not a boundary](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)
- [ ] Day 4: [T04 · The lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) + run [L00 · Tour](../labs/L00-setup/README.md)
- [ ] Day 5: [B01 · EchoLeak](../06-breach-anatomies/B01-echoleak.md) + [B02 · GitHub MCP toxic flow](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)
- [ ] Day 6: [B05 · Agent edits its own guardrails](../06-breach-anatomies/B05-agent-edits-own-guardrails.md) + browse the [Incident Atlas](../06-breach-anatomies/incident-atlas.md)
- [ ] Day 7: [S00 · Design review method](../08-system-design/S00-design-review-method.md) + [Agent builder checklist](../09-practice/agent-builder-checklist.md)

### Track C · Engineer building AI apps & agents (~1 month)

Hands-on path for developers shipping tool-using agents, RAG apps, or MCP servers.

- [ ] Week 1 — Foundations & Trust Boundaries: `F04`, `F09`, `F10`, `F11`, `F12`, `P02`, `P05`, `P07`, `P11`
- [ ] Week 2 — Core Failure Modes & Break-and-Fix Labs: `T01`–`T04`, plus complete [L00](../labs/L00-setup/README.md), [L01](../labs/L01-jailbreak-prompt-leak/README.md), [L02](../labs/L02-poisoned-web-page/README.md), [L03](../labs/L03-markdown-image-exfil/README.md), and [L04](../labs/L04-lethal-trifecta/README.md) (continue through `L05`–`L21` as you cover MCP, SQL, RAG, memory, and architecture defenses)
- [ ] Week 3 — Real Breaches & Crosswalk: `B01`–`B05` (and additional anatomies in `B06`–`B18`) and [004 · The Rosetta Stone](004-rosetta-stone-crosswalk.md)
- [ ] Week 4 — Apply to Your System: run [S00 · Design review method](../08-system-design/S00-design-review-method.md) on your own product and audit against [Agent builder checklist](../09-practice/agent-builder-checklist.md)

### Track D · Security engineer / architecture design review (2–4 weeks)

Focused on architecture reviews, threat modeling, framework fluency, and explaining trade-offs clearly.

- [ ] Phase 1 — Mental Models & Frameworks: `P07`, `P11`, `T01`–`T04`, [004 · Rosetta Stone](004-rosetta-stone-crosswalk.md)
- [ ] Phase 2 — All Flagship Breaches: `B01`–`B18` + scan the full [Incident Atlas](../06-breach-anatomies/incident-atlas.md) (focus on root-cause principles)
- [ ] Phase 3 — Design Reviews: master [S00 · Design review method](../08-system-design/S00-design-review-method.md) and walk through [Secure Architecture Case Studies](../08-system-design/README.md)
- [ ] Phase 4 — Drill & Labs: pass Stage 2 (`--stage defend`) on `L01`–`L21` (start with `L01`–`L08` + `L17`–`L18`) and drill [Self-check Q&A](../09-practice/self-check-qa.md) + [Glossary](../09-practice/glossary.md)

### Track E · Technical leader / GRC (~1 day)

- [ ] Read [T02 · Model is not a boundary](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md) and [T04 · The lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)
- [ ] Skim [B01 · EchoLeak](../06-breach-anatomies/B01-echoleak.md) and [B04 · Supabase MCP](../06-breach-anatomies/B04-supabase-mcp.md) to see how non-bugs become breaches
- [ ] Review [004 · The Rosetta Stone](004-rosetta-stone-crosswalk.md) and [Agent builder checklist](../09-practice/agent-builder-checklist.md) for engineering gate criteria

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
