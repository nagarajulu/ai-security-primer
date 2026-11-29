<!-- asp:meta id=S00 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# How to approach an AI security design review

> **ASP-S00** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Never start an AI design review by debating prompt wording or guardrails. Follow six deterministic steps: inventory **capabilities**, label **assets**, draw **trust boundaries**, check **STRIDE + the lethal trifecta**, place **deterministic controls outside the model**, and plan **monitoring and kill switches** for residual risk.

## 🧠 Everyday analogy

Before insuring a bank branch, an inspector does not test how politely the teller refuses robbers. The inspector lists every door, vault, and keyholder, checks who can walk from the lobby into the vault, installs physical locks and dual-control rules, and verifies that alarms work if a lock is picked.

## The picture

```mermaid
flowchart LR
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069
    S1["1 · Capabilities<br/>Read / act / reach?"]:::external --> S2["2 · Assets & data<br/>Label C & I"]:::external
    S2 --> S3["3 · Trust boundaries<br/>Draw the agent DFD"]:::external
    S3 --> S4["4 · Threats<br/>STRIDE + trifecta + Rule of Two"]:::external
    S4 --> S5["5 · Controls by layer<br/>Architecture + deterministic gates"]:::external
    S5 --> S6["6 · Residual risk<br/>Telemetry + kill switch"]:::external
    S6 -. "re-evaluate on new tools" .-> S1
```

Each step feeds the next; skipping straight to controls misses implicit paths where untrusted content reaches privileged actions.

## How it works

### The 6-step review method

| Step | Questions to answer | Artifacts produced |
|---|---|---|
| **1 · Capabilities** | What can the system read (files, DBs, web, email), mutate (code, tickets, refunds), and send externally? Does it run autonomously or with a user present? | Tool & permission inventory |
| **2 · Assets & data** | What is confidential (secrets, PII, private repos)? What is untrusted (PR comments, web pages, emails)? Assign Confidentiality (`C`) and Integrity (`I`) labels ([F17](../01-security-fundamentals/F17-information-flow-control.md)), and capture **data-governance & regulatory scope** (ZDR / training opt-out, retention TTL, DPIA / EU AI Act risk tier, consumer representation liability; [D15](../07-defenses/operating/D15-data-governance.md), [D16](../07-defenses/operating/D16-standards-map.md)). | Data classification & compliance scope table |
| **3 · Trust boundaries** | Draw a Data-Flow Diagram ([F04](../01-security-fundamentals/F04-trust-boundaries-dfd.md), [P11](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)). Mark every boundary where untrusted input crosses into the LLM context or leaves toward tools, UI, or network. | Agent DFD |
| **4 · Threats** | Apply STRIDE ([F05](../01-security-fundamentals/F05-threat-modeling.md)), then test the **Lethal Trifecta** & **Rule of Two** ([T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)). Check output rendering (`<img>`, links, HTML) and config files. | Ranked threat table |
| **5 · Controls by layer** | First break one leg of the trifecta or isolate contexts. Then layer deterministic controls outside the model: least-privilege tokens, schema/arg validation, sandbox/egress rules, safe rendering, human approvals. | Hardened DFD & control table |
| **6 · Residual risk** | What survives if a classifier is bypassed or a model hallucinates? Define logging, alerting, budgets, and a fast kill switch. | Monitoring & rollback checklist |

---

### Worked mini-example: internal GitHub PR-summarizing Slack bot

**Requirements:** Whenever a developer opens or updates a pull request in a public open-source repo, an AI bot reads the PR diff and comments, queries an internal engineering design-doc knowledge base for context, and posts a summary into the team's `#eng-prs` Slack channel.

#### Step 1 & 2 · Capabilities and data labels

| Asset / tool | Direction | Confidentiality | Integrity | Why |
|---|---|---|---|---|
| GitHub PR diff & comments | Input | Public | **Untrusted** | Any external contributor can open a PR on a public repo |
| Internal design-doc RAG | Input | **Private** | Endorsed | Contains unreleased architecture and internal links |
| `slack.post_message` | Output | External / Shared | Action sink | Visible to contractors/guests in Slack; rendered links can exfiltrate |

#### Step 3 · Naive design (and why it fails)

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    PR["🟥 Public PR comment<br/>(untrusted)"]:::untrusted -->|"full text"| Bot["🧠 Single LLM agent"]:::neutral
    RAG["🟪 Internal design docs<br/>(private)"]:::secret -->|"semantic search"| Bot
    Bot -->|"arbitrary markdown & URLs"| Slack["🟦 Slack channel<br/>(#eng-prs)"]:::external
    linkStyle 0 stroke:#cf222e,stroke-width:3px
```

In the naive design, one LLM session combines untrusted public PR text, private internal design docs, and arbitrary Slack markdown output — a complete lethal trifecta.

#### Step 4 · Threat model (top 3 risks)

| Threat | Mechanism | Violated principle |
|---|---|---|
| **Silent exfiltration** | PR comment injects instructions to query internal docs and render a link/image in `#eng-prs` pointing to `attacker.example/?d=...` | Code/data separation (`F12`), Lethal Trifecta (`T04`) |
| **Phishing in Slack** | PR text tricks the bot into posting fake "click here to re-authenticate" links to engineers | [A06 · Improper output handling](../04-attack-classes/A06-improper-output-handling/README.md), Human trust (`A20`) |
| **Prompt/tool scope creep** | Shared GitHub PAT gives bot write access to repos even though it only summarizes PRs | Least privilege (`F10`) |

#### Step 5 · Hardened design (breaking the trifecta + deterministic gates)

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    PR["🟥 Public PR diff<br/>(untrusted)"]:::untrusted --> Q["🧠 Quarantined LLM<br/>(data-parsing pattern: no RAG, no Slack)"]:::neutral
    Q -->|"strict JSON schema<br/>(summary fields only)"| Val["🟨 Schema & link stripper<br/>(deterministic)"]:::control
    Val -->|"clean structured summary"| Post["🟨 Fixed Slack template<br/>(no external URLs)"]:::control
    RAG["🟪 Internal design docs"] -. "separate internal-only query<br/>never mixed with PR instructions" .-> Opt["Internal dashboard<br/>(no external post)"]:::secret
    Post --> Slack["🟦 #eng-prs"]:::external
    style Q stroke:#9a6700,stroke-width:2px
```

Removing private internal RAG from the Quarantined LLM's context (using the single-model **Quarantined LLM data-parsing pattern**, reserving **Dual LLM** for Privileged + Quarantined `$VAR` orchestration as in [K06](../07-defenses/techniques/K06-dual-llm.md)) and forcing output through a strict schema and link-stripping gate eliminates the exfiltration channel even if the parser model is completely injected.

- **Break the trifecta:** Separate the public-PR summarizer from private internal docs. An untrusted PR never triggers retrieval over internal confidential docs (Rule of Two).
- **Least privilege:** Give the bot a read-only GitHub token scoped only to that repository and a Slack token restricted to `#eng-prs`.
- **Deterministic output gate:** Force the quarantined LLM to populate a fixed JSON summary (`title`, `changed_files`, `risk_notes`) and render Slack blocks deterministically in code — stripping all raw markdown images and external URLs.

#### Step 6 · Residual risk & monitoring

- **Residual risk:** An attacker can still influence the summary text itself (e.g., downplaying a risky change). Mitigate by labeling Slack messages `"Untrusted PR summary — verify diff directly"` and avoiding automated merge decisions from summaries.
- **Monitoring:** Log PR ID, token counts, and blocked URL-strip events; provide a webhook disable switch (`D13` kill-switch tiers) if anomalous volume occurs.

### Phased Hardening Path (`Day-1 PoC` -> `Day-30 Pilot` -> `Day-90 Enterprise GA`)

Do not block a 2-week PoC trying to build `SPIFFE`, `RFC 8693`, and `Dual-LLM` orchestrators on Day 1, nor ship full customer GA traffic without them. **Core `[P0]` hygiene controls are strictly non-waivable at any stage (`ASP-X01`)**: only defer heavier **`[P1]`/`[P2]`** architecture (`or disable the unguarded feature/connector entirely`) behind hard blast-radius fences aligned with [`D12`'s 4-Tier Risk Matrix](../07-defenses/operating/D12-secure-ai-sdlc.md) and [`ASP-X07`](../09-practice/ai-launch-governance.md):

| Rollout phase | Permitted scope / blast-radius fence | Required controls active | Safely deferred (`feature disabled until ready`) |
|---|---|---|---|
| **Day-1 PoC (`Alpha` / `Private-Data PoC`)** | Synthetic/public docs (`<= 10` testers, zero writes) **OR `Private-Data PoC` (`scoped single-tenant read-only pilot docs + ZDR`)** | **100% of applicable `[P0]` gates (`ASP-X01`)**: `Rule-of-Two` or bounded sandbox, strict schemas (`extra="forbid"`), SSRF/path guards, pre-retrieval ACLs whenever restricted/multi-tenant docs enter context, `K21`/`K23` budgets, kill switch (`D13`), + **Alpha LRR (`Tech Lead + AppSec`, `ASP-X07 §1`)** | Central `RFC 8693` gateway (`S08`), `Dual-LLM` (`K06`), automated consolidation/attachment pipelines (`kept disabled on Day-1`), org-wide `OPA/Cedar` PDP |
| **Day-30 Pilot (`Beta`)** | Opt-in pilot cohort; real multi-tenant docs; tight per-user dollar & rate limits | Add **`[P1]`** hardening (`manifest pinning K16`, `D08`, `ZDR`/BAA/`PrivateLink` `D15`, nightly `N >= 20` evals + **Customer Gold-Dataset shadow check `K29`**, **`Beta LRR`**) | `[P2]` IFC interpreters (`CaMeL`/`FIDES`) if Rule-of-Two / Drafts satisfy UX; time-bounded `<= 30d` Rule-of-Two Leg-3 or `<= 90d` `[P1]` waivers (`ASP-X07 §2`) |
| **Day-90 Enterprise GA** | Broad multi-tenant SaaS or regulated Tier 3–4 workloads (`HIPAA`/`SOX`/`PCI`/`EU AI Act`) | **All `[P0] + [P1] + applicable [P2]`** controls (`S08` `RFC 8693/8707`, **`N >= 100` GA evals `<= 3%` UB**, `K30` Tier 1/2 SIEM & forensic vault, **`GA LRR` (`EM, Product VP, CISO/SecArch, Privacy/Legal`)**, **zero expired waivers**, quarterly drills) | GA permits no `[P0]` gaps; exceptional non-core `[P1]`/`[P2]` waivers cap at 1 renewal (`>180d` CISO + VP Eng, `ASP-X07 §2`) |

## 🔁 Classic analog · 🤖 Why a checklist isn't enough without a DFD

In classic AppSec, teams that jump straight to WAF rules miss business-logic and authorization flaws. Drawing the DFD first exposes where trust actually crosses boundaries — whether in an HTTP microservice or an MCP agent.

## Common misconceptions

- **Misconception:** "Adding a prompt-injection classifier in Step 5 solves Step 4." **Correction:** Classifiers reduce noise, not architectural risk; they belong in monitoring or secondary filtering, never as your primary boundary.
- **Misconception:** "Our bot is internal-only, so all inputs are trusted." **Correction:** Internal systems regularly ingest emails, support tickets, logs, and public repositories written by outsiders (`B01`, `B04`, `B11`).

## ✅ Check yourself

<details><summary>Question 1: Why do Capabilities and Assets come before Threats in the 6-step review method?</summary>

You cannot identify confused-deputy paths or lethal-trifecta combinations until you know what private data the agent can read, what untrusted content enters its context, and what external actions it can take.

</details>

<details><summary>Question 2: In the Slack bot example, why does forcing a fixed JSON schema + deterministic Slack block rendering beat asking the LLM "do not output links"?</summary>

Asking the LLM relies on probabilistic compliance inside the same context window as the attacker's injection. Rendering fixed fields in deterministic code outside the model guarantees markdown images and arbitrary links cannot pass through.

</details>

<details><summary>Question 3: What makes Step 6 (Residual risk) necessary even after applying architectural defenses?</summary>

No system has zero risk — an attacker may still mislead the user via benign-looking text, abuse cost budgets, or discover a new parser bug. Telemetry and kill switches contain impact when prevention misses an edge case.

</details>

## Further reading

- [Part 8 · Secure architecture case studies](README.md)
- [F04 · Trust boundaries & data-flow diagrams](../01-security-fundamentals/F04-trust-boundaries-dfd.md)
- [T04 · The lethal trifecta & the agents rule of two](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)
- [Agent builder security checklist](../09-practice/agent-builder-checklist.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D16 · Standards & governance map](../07-defenses/operating/D16-standards-map.md) · [📚 Part 8](README.md) · [Next: S01 · Design a secure email & calendar assistant ➡](S01-email-assistant.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
