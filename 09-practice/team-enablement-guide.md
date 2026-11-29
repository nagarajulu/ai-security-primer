<!-- asp:meta id=X08 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Team enablement, facilitation & competency guide

> **ASP-X08** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Turning an individual reference primer into shared team muscle takes structured group practice.** Use these ready-to-run artifacts straight out of the box: a **4-week team study-group syllabus**, a **45-minute lunch-and-learn script**, two **60-minute breach tabletop exercises**, a **30/60/90-day new-hire onboarding track**, and a **competency leveling & architecture design-review calibration rubric** across Mid, Senior, and Staff engineers.

## 🧠 Everyday analogy

Handing every engineer on a product team a 150-page fire-safety manual never passes a surprise inspection; running one 45-minute extinguisher demo, one quarterly fire drill, and clear role expectations turns written guidance into fast instinct under deadline pressure.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Onb["1 · Day-1..90 Onboarding<br/>(Labs L01·L04·L08 + P05/T04)"]:::trusted --> Grp["2 · 4-Week Study Group /<br/>45-Min Lunch & Learn"]:::control
    Grp --> Drill["3 · 60-Min Tabletop Drills<br/>(D13 IR + B02/B08 Injects)"]:::control
    Drill --> Cal["4 · Competency & S00 Review Bar<br/>(Mid / Senior / Staff Signals)"]:::trusted
```

## 1 · Ready-to-run 4-week team study group (`4 × 45 min`)

Assign short async pre-reads (`~20 min/week`), then spend 45 minutes together running the lab live and debating trade-offs:

| Week | Async pre-read | 45-min live agenda | Live Break-and-Fix lab & facilitator prompt |
|---|---|---|---|
| **Week 1 · Why Prompts Fail** | `P05`, `T01`, `T02`, `T04` | `10m` Code/data collapse demo · `25m` Run Break/Fix together · `10m` Identify internal agents holding all 3 Trifecta legs | `cd labs && python3 -m labkit run L04` → Prompt: *"Where do untrusted inputs, private stores, and external sinks meet in our current architecture?"* |
| **Week 2 · Prompt Leaks & Argument Bugs** | `A01`, `A04`, `A09`, `K15`, `K19` | `15m` Secret extraction & SQL/path bugs · `20m` Walkthrough solution in `labs/_solutions/` · `10m` Audit codebase for `shell=True`/prefix SQL checks | `L01` + `L08` / `L09` → Prompt: *"Which secrets live in env vars or prompts today that belong in a broker (`K19`)?"* |
| **Week 3 · MCP & Coding Agent Supply Chain** | `P07`, `A08`, `A10`, `D07`, `D09` | `15m` Tool poisoning + `.cursor/mcp.json` walkthrough · `20m` Inspect pinning (`K16`) & protected-path checks · `10m` Team IDE policy review | `L05` + `L13` → Prompt: *"How do we stop unpinned `npx @latest` MCP servers without blocking developer speed?"* |
| **Week 4 · System Design Clinic (`S00`)** | `S00`, `D01`, one case study (`S04` or `S08`) | `30m` Whiteboard a real team feature using `S00` Steps 1–6 · `15m` Map gaps onto `[P0]`/`[P1]` sprint tickets (`X01`) | Prompt: *"Which single structural change eliminates one Trifecta leg or adds a deterministic PEP before launch?"* |

## 2 · 45-minute team lunch-and-learn outline (`zero prep`)

- **`0:00–0:05` · Setup:** Explain one core thesis from [`T01`](../03-why-ai-breaks-security/T01-code-data-collapse.md): LLMs flatten trusted code and untrusted strings into one token buffer, just like classic SQL concatenation (`F12`).
- **`0:05–0:15` · The Mental Model:** Present the three fire-triangle circles of the **Lethal Trifecta (`T04`)** (`Private Data` + `Untrusted Input` + `External Communication`).
- **`0:15–0:30` · Two Real Incidents:** Walk through **`EchoLeak` (`B01`)** (zero-click Markdown image CSP bypass) and **GitHub MCP (`B02`)** (poisoned public issue reading private repos + PR leak).
- **`0:30–0:40` · Live Terminal Demo:** Run `cd labs && python3 -m labkit run L04` (`Stage 1 exploit`), then show the ~10-line deterministic policy fix in `app/policy.py` (`Taint tracking`, `K13`).
- **`0:40–0:45` · Next-Sprint Action:** Share [`X01` `[P0]` Must-Ship gates](agent-builder-checklist.md#p0-day-1-must-ship) and pick one internal agent to review via [`S00`](../08-system-design/S00-design-review-method.md).

## 3 · Two scripted 60-minute breach tabletop drills (`D13`)

Run with **Facilitator**, **Product/Agent Lead**, **Platform/Infra**, **SecOps/IR**, and **Legal/TPM**:

### Drill A · Poisoned GitHub Issue / MCP Agent Secret Exfiltration (`B02` + `L04` shape)

- **`T+00` Inject 1:** Support alerts fire — an internal coding/triage assistant processed a public GitHub issue and opened three outbound pull requests referencing suspicious internal config snippets. Ask: *"Can SIEM traces show which untrusted issue triggered which tool call (`K30`), and do we have a per-connector kill switch (`D13`)?"*
- **`T+20` Inject 2:** Canary alert (`K24`) triggers on an encoded string inside outbound webhook telemetry (`SEV-1`). Ask: *"Who holds authority to flip the kill switch (`SRE` vs `SecOps` vs `Product`), how do we revoke active 5-minute OBO tokens, and what goes in our Tier-2 encrypted forensic vault (`no PII in general SIEM`)?"*
- **`T+40` Inject 3:** Legal asks whether customer data left the tenant boundary. Ask: *"Classify `SEV-1..SEV-3` (`D13`), identify statutory notification timers (`GDPR 72h / SEC 4d`), and pick permanent `K29` CI regression tests."*

### Drill B · Autonomous Ops Agent Runaway & Prod Mutation (`B08` + `A21` shape)

- **`T+00` Inject 1:** Alert triggers on `$4,200` inference spend spike in 15 minutes alongside high DB query volume (`A21`, `B08`). Ask: *"Which `K23` per-session caps/loop breakers failed, and how do you distinguish prompt-loop denial-of-wallet from unauthorized schema changes?"*
- **`T+20` Inject 2:** Engineers discover staging DB credentials also unlocked a production read replica or storage path (`B08`). Ask: *"Execute rollback vs rebuild (`graceful static UX fallback`), isolate IAM scopes (`K20`), and verify deletion/restore integrity without trusting agent prose."*
- **`T+40` Debrief Rubric:** Verify every gap maps to `[P0]`/`[P1]` controls in [`X01`](agent-builder-checklist.md) and concrete engineering tickets.

## 4 · 30 / 60 / 90-day new-hire security onboarding track

| Milestone | Required reading & labs | Practical verification deliverable |
|---|---|---|
| **Day 14** (`First two weeks`) | [`P05`](../02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md), [`T01`](../03-why-ai-breaks-security/T01-code-data-collapse.md), [`T02`](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md), [`T04`](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md); pass Labs **`L00`, `L01`, `L04`, `L08`** | Local `python3 -m labkit selftest` excerpt passing assigned labs + identifies 3 trust boundaries on team's main agent |
| **Day 30** (`First sprint shipping`) | [`D04`–`D09`](../07-defenses/patterns/README.md), [`K14`–`K19`](../07-defenses/techniques/README.md), [`X09` Cookbook](sdk-security-cookbook.md); complete **`L05`, `L07`, `L09`, `L13`** | Ships tool/MCP PR with strict schema validation (`extra="forbid"`), `[P0]` `X01` checklist verification, and deterministic PEP unit test |
| **Day 60–90** (`Autonomous feature owner`) | [`S00`](../08-system-design/S00-design-review-method.md), relevant Part 8 design (`S01`–`S13`), [`K29`](../07-defenses/techniques/K29-red-teaming-evals.md), [`K30`](../07-defenses/techniques/K30-observability.md), [`X07` LRR](ai-launch-governance.md) | Authors and defends one `S00` 6-step AI design review + wires `K29` regression eval + kill-switch test before feature GA |

## 5 · Engineering competency leveling & `S00` design-review calibration signals

Use these benchmark signals to calibrate career-ladder expectations and architecture design-review readiness across engineering levels (`pair directly with S00, S05, and S08 drills`):

| Competency bar | Core mastery (`curriculum + labs`) | Strong calibration signal (what good looks like) | Red-flag signal (coaching / remediation needed) |
|---|---|---|---|
| **Mid / Product AI Engineer (`L4`)** | All `101` fundamentals + `P05`, `P07`, `T04`, `K15`, `K21`, `X01` `[P0]`, `X09`; `L01`–`L09` | Places validation, SQL read-only roles, and egress checks deterministically in harness wrappers (`P05`/`K15`), separates secrets out of prompts/env (`K19`), strips external Markdown images (`K21`) | Assumes system-prompt rules (`"never reveal PII"`), `startswith("SELECT")`, or `127.0.0.1` binding stops attacks |
| **Senior Engineer / Tech Lead (`L5`)** | Core + `201` tier (`D02`–`D11`, `K13`–`K23`, `D12`); passes `L10`–`L21`; leads `S01`–`S05`, `S10`–`S11` reviews | Applies **Rule of Two (`D04`)** without freezing multi-turn UX (`draft-only`, task-scoped sub-sessions), wires `RFC 8707`/`8693` scoped OBO tokens (`K20`), prevents parallel-tool taint TOCTOU (`P05`) | Proposes monolithic service-account tokens (`S08`), global session boolean lockouts (`K13`, `K14`), or relies on LLM-judge gating (`T02`) |
| **Staff Engineer / AI Security Architect (`L6`)** | Full primer incl. `301` tier (`S03`, `S06`–`S09`, `S12`–`S13`, `D13`–`D16`, `X07`, `K07`–`K11`) | Designs Day-1 MVP -> Day-90 phased rollouts (`S00`), isolates multi-tenant vector/KV-cache/GPU topologies (`D15`), bridges brownfield SAML/legacy ERPs cleanly (`D10`, `S05`), defines kill-switch & compliance governance (`X07`, `D13`, `D16`) | Over-engineers research compilers (`CaMeL`) on Day-1 PoCs without solving IAM/ZDR/residency or fails to account for real-world latency/TCO trade-offs |

## Common misconceptions

- **"AI security training means one annual slide deck on 'be careful with prompts'."** → False. Hands-on Break-and-Fix exercises (`L04`, `L08`, `L13`) paired with 45-minute `S00` whiteboard clinics retain concepts far better than passive compliance modules.
- **"Only Staff engineers need to understand trust boundaries."** → False. Every Mid-level engineer calling tools, SQL, file paths, or MCP servers touches Reference Monitor (`F11`) code directly (`Day-14` milestone).

## ✅ Check yourself

<details><summary>Question 1: Why does the Week 1 study group pair `T04` immediately with running `Lab L04` (`stage attack` then `defend`)?</summary>

Watching indirect injection read `secrets.env` in `L04` turns the abstract Lethal Trifecta (`T04`) into an unforgettable live failure trace, and fixing it in ~10 lines of `app/policy.py` proves deterministic enforcement beats prompt engineering.

</details>

<details><summary>Question 2: What separates a Senior (`L5`) Rule-of-Two design answer from a naive lockdown?</summary>

A Senior design preserves product usability by using **ephemeral per-thread isolation (`S01`)**, **Quarantined JSON extraction (`D02`)**, or **draft-only downgrade + human approval (`D06`)** rather than permanently freezing multi-turn sessions after the first external document read.

</details>

<details><summary>Question 3: Which two checks must tabletop Drill A validate around `K30` and `D13` telemetry?</summary>

First, that scrubbed **Tier 1 SIEM telemetry** lets responders trace `untrusted doc -> secret access -> attempted sink` causality; second, that volatile unredacted snapshots go strictly to an **envelope-encrypted Tier 2 forensic vault**, while active short-TTL OBO tokens can be revoked rapidly.

</details>

## Further reading

- [002 · Study plans](../00-start-here/002-study-plans.md) · [S00 · Secure AI design review method](../08-system-design/S00-design-review-method.md)
- [X01 · Agent builder checklist](agent-builder-checklist.md) · [X07 · Launch governance & waivers](ai-launch-governance.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X07 · AI launch governance, waivers & vendor risk (TPRM)](ai-launch-governance.md) · [📚 Part 9](README.md) · [Next: X09 · SDK & framework security cookbook ➡](sdk-security-cookbook.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
