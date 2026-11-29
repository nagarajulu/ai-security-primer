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

> [!NOTE]
> **Pre-flight setup (`5 min` before Week 1):** Ensure `Python 3.10+`, run commands from `cd labs`, and note for Windows teams that **`L08` (`symlink` creation) requires WSL2 or a Linux Dev Container** (macOS/Linux run natively).

Assign realistic async pre-reads (`30–45 min/week`: 2–3 core chapters + optional deep-dives), then run one focused live Break-and-Fix lab together:

| Week | Async pre-read (`30–45 min`) | 45-min live agenda | Live Break-and-Fix lab & facilitator prompt |
|---|---|---|---|
| **Week 1 · Why Prompts Fail** | Core: [P05](../02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md), [T01](../03-why-ai-breaks-security/T01-code-data-collapse.md), [T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) *(Opt: [T02](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md))* | `10m` Code/data collapse demo · `25m` Run `L04` Break/Fix together · `10m` Map internal agents holding all 3 Trifecta legs | `cd labs && python3 -m labkit run L04` ([Lab L04](../labs/L04-lethal-trifecta/README.md)) → *"Where do untrusted inputs, private stores, and external sinks meet in our current architecture?"* |
| **Week 2 · Prompt Leaks & Argument Bugs** | Core: [A09](../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md), [K15](../07-defenses/techniques/K15-argument-guards.md), [K19](../07-defenses/techniques/K19-secret-brokering.md) *(Opt: [A01](../04-attack-classes/A01-direct-prompt-injection/README.md), [A04](../04-attack-classes/A04-system-prompt-leakage/README.md))* | `15m` Secret extraction & SQL injection (`L01` + `L09`) · `20m` Inspect [`L01` solution policy](../labs/_solutions/L01-jailbreak-prompt-leak/app/policy.py) & SQL AST diff · `10m` Audit codebase for `shell=True`/prefix SQL checks | [L01](../labs/L01-jailbreak-prompt-leak/README.md) + [L09](../labs/L09-readonly-sql/README.md) *(run [L08](../labs/L08-path-traversal/README.md) async under WSL2/Dev Container on Windows)* → *"Which secrets live in env vars or prompts today that belong in a broker (`K19`)?"* |
| **Week 3 · MCP & Coding Agent Supply Chain** | Core: [P07](../02-how-ai-and-agents-work/P07-model-context-protocol.md), [D07](../07-defenses/patterns/D07-securing-mcp.md), [D09](../07-defenses/patterns/D09-securing-coding-agents.md) *(Opt: [A08](../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md), [A10](../04-attack-classes/A10-agent-config-tampering/README.md))* | `15m` Tool poisoning & `.mcp.json` demo · `20m` Inspect manifest pinning ([K16](../07-defenses/techniques/K16-tool-definition-pinning.md)) & protected paths · `10m` Review team MDM IDE settings | [L05](../labs/L05-tool-poisoning/README.md) + [L13](../labs/L13-config-self-modification/README.md) → *"How do we block unpinned `npx @latest` MCP servers without slowing developer velocity (`D14`)?"* |
| **Week 4 · System Design Clinic (`S00`)** | Core: [S00](../08-system-design/S00-design-review-method.md), [D01](../07-defenses/patterns/D01-defense-in-depth-stack.md), one case ([S04](../08-system-design/S04-enterprise-rag.md) or [S08](../08-system-design/S08-mcp-gateway.md)) | `30m` Whiteboard a real team feature using [S00](../08-system-design/S00-design-review-method.md) Steps 1–6 · `15m` Map gaps onto `[P0]`/`[P1]` tickets ([X01](agent-builder-checklist.md)) | No lab coding → *"Which single structural change eliminates a Trifecta leg or adds a deterministic PEP before launch?"* |

## 2 · 45-minute team lunch-and-learn outline (`zero prep`)

- **`0:00–0:05` · Setup:** Explain one core thesis from [`T01`](../03-why-ai-breaks-security/T01-code-data-collapse.md): LLMs flatten trusted code and untrusted strings into one token buffer, just like classic SQL concatenation (`F12`).
- **`0:05–0:15` · The Mental Model:** Present the three fire-triangle circles of the **Lethal Trifecta (`T04`)** (`Private Data` + `Untrusted Input` + `External Communication`).
- **`0:15–0:30` · Two Real Incidents:** Walk through **`EchoLeak` (`B01`)** (zero-click Markdown image CSP bypass) and **GitHub MCP (`B02`)** (poisoned public issue reading private repos + PR leak).
- **`0:30–0:40` · Live Terminal Demo (`working solution toggle`):** Run `cd labs && python3 -m labkit run L04 --solution attack` (`captures simulated flag via exfil_webhook`), inspect the ~10-line deterministic policy fix in [`labs/_solutions/L04-lethal-trifecta/app/policy.py`](../labs/_solutions/L04-lethal-trifecta/app/policy.py), then run `python3 -m labkit run L04 --solution defend` (`blocks sink cleanly`, leaving the starter files untouched!).
- **`0:40–0:45` · Next-Sprint Action:** Share [`X01` `[P0]` Must-Ship gates](agent-builder-checklist.md#p0-day-1-must-ship) and pick one internal agent to review via [`S00`](../08-system-design/S00-design-review-method.md).

## 3 · Two scripted 60-minute breach tabletop drills (`D13`)

Run both drills on a uniform `T+00 / T+15 / T+30 / T+45 Debrief & X01 Ticket Capture` cadence with **Facilitator**, **Product/Agent Lead**, **Platform/SRE**, **SecOps/IR**, and **Privacy/Legal/TPM**:

### Drill A · Poisoned GitHub Issue / MCP Agent Secret Exfiltration (`B02` + `L04` shape)

- **`T+00` Inject 1:** Support alerts fire — an internal coding/triage assistant processed a public GitHub issue and opened three outbound pull requests referencing suspicious internal config snippets. Ask: *"Can SIEM traces show which untrusted issue triggered which tool call (`K30`), and do we have a per-connector kill switch (`D13`)?"*
  <details><summary>Facilitator answer key & expected signals (`Inject 1`)</summary>

  **Expected:** Correlated `trace_id` + `asp.taint_labels` (`"UNTRUSTED"` -> `"SECRET"` -> sink) and persisted `asp.source_artifact_id` (`K30`, `D13`); unilateral Tier-A connector disable on-demand (`<= 15m` MTTR). **Red flag:** Waiting for LLM API provider logs (`which omit internal workspace reads`) or needing code deploys to disable the PR connector.

  </details>
- **`T+15` Inject 2:** Canary alert (`K24`) triggers on an encoded string inside outbound webhook telemetry (`SEV-1`). Ask: *"Who holds authority to flip the kill switch (`SRE` vs `SecOps` vs `Product`), how do we revoke active 5-minute OBO tokens, and what goes in our Tier-2 encrypted forensic vault (`no PII in general SIEM`)?"*
  <details><summary>Facilitator answer key & expected signals (`Inject 2`)</summary>

  **Expected:** Unilateral shutdown authority held by **`On-Call SRE` + `SecOps Lead`** (`async EM notification <= 15m`, `MTTD <= 5m`, `MTTR <= 15m`, `D13`); revoke `OBO`/refresh families + `RFC 7591` clients + cloud `STS` credentials paired with gateway `jti`/`sub` revocation caches/`CAE` (`NOT` restarting stateless pods); full unredacted transcripts go ONLY to the **separate-KMS WORM-locked Tier-2 forensic vault**. **Red flag:** Waiting on VP sign-off or streaming raw secrets into general ClickHouse SIEM.

  </details>
- **`T+30` Inject 3:** Legal asks whether customer data left the tenant boundary. Ask: *"Classify `SEV-1..SEV-3` (`D13`), identify customer SLAs & statutory notification timers, and pick permanent `K29` CI regression tests."*
  <details><summary>Facilitator answer key & expected signals (`Inject 3`)</summary>

  **Expected:** Confirm `SEV-1`; **`<= 24h` preliminary customer SLA** (`D13` / `ASP-X07`); **`DORA`/`NIS2` `24h` early warning / `72h` notice**; **`GDPR Art. 33` `72h`**; **`EU AI Act Art. 73` (`2d` critical infra/widespread rights, `10d` death, `15d` general serious — High-Risk Providers / `Art. 26(5)` Deployers)**; **`SEC 8-K` `4 business days`** (`post-materiality, separate Legal decision owner`, `D12`); plus deterministic `K29` regression unit test (`< 90s` CI). **Red flag:** Delaying GDPR/DORA/NIS2 while debating SEC materiality.

  </details>
- **`T+45` Debrief & `X01` Ticket Capture:** Audit every gap against [`X01`](agent-builder-checklist.md) `[P0]`/`[P1]` controls (`K19` broker, `K20` OBO revocation, `D13` kill switch) and assign owners + sprint due dates.

### Drill B · Autonomous Ops Agent Runaway & Prod Mutation (`B08` + `A21` shape)

- **`T+00` Inject 1:** Alert triggers on `$4,200` inference spend spike in 15 minutes alongside high DB query volume (`A21`, `B08`). Ask: *"Which `K23` per-session caps/loop breakers failed, and how do you distinguish prompt-loop denial-of-wallet from unauthorized schema changes?"*
  <details><summary>Facilitator answer key & expected signals (`Inject 1`)</summary>

  **Expected:** Hard session USD ceiling, `max_steps`, consecutive invalid-arg breaker (`<= 3`), and duplicate-call hash circuit breaker (`2nd identical call`, `K23`) + stream abort propagation; correlate `asp.session.usd_cost` vs DDL audit logs (`SELECT` AST violations / `NOBYPASSRLS` denials).

  </details>
- **`T+15` Inject 2:** Engineers discover staging DB credentials also unlocked a production read replica or storage path (`B08`). Ask: *"How do you execute immediate credential/sandbox containment (`graceful degradation`)?"*
  <details><summary>Facilitator answer key & expected signals (`Inject 2`)</summary>

  **Expected:** Trip Tier-A/C kill switch (`drop mutating DB connectors -> deterministic static UX`), revoke `cloud STS` temporary creds + OAuth refresh tokens (`D13` Step 4), quarantine agent sandboxes, and split staging vs prod IAM (`hard environment separation [P0]`).

  </details>
- **`T+30` Inject 3:** The autonomous ops agent previously claimed `"all test tables cleaned up cleanly"`. Ask: *"Verify deletion and DB restore integrity cleanly without trusting agent prose."*
  <details><summary>Facilitator answer key & expected signals (`Inject 3`)</summary>

  **Expected (`D13` Step 5):** Verify backup restoration and storage state strictly using **independent database checksums, row-count snapshots, and immutable SQL/audit-log diffs** (`never ask the LLM to self-verify rollback`), and quarantine any persisted `.agent/` rules (`L13`) or agent memories (`L11`).

  </details>
- **`T+45` Debrief & `X01` Ticket Capture:** Map every missing control directly to `X01` `[P0]` environment separation / read-only DB transactions (`L09`) / `K23` budget tickets.

## 4 · 30 / 60 / 90-day new-hire security onboarding track

*Prerequisite: `cd labs && Python 3.10+` (`WSL2 / Dev Container` on Windows for `L08` symlinks).*

| Milestone | Required reading & labs | Practical verification deliverable |
|---|---|---|
| **Day 14** (`First two weeks`) | [`P05`](../02-how-ai-and-agents-work/P05-tool-calling-and-agent-loop.md), [`T01`](../03-why-ai-breaks-security/T01-code-data-collapse.md), [`T02`](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md), [`T04`](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md); pass Labs **`L00`, `L01`, `L04`, `L08`** | Run `cd labs && python3 -m labkit check L00 && python3 -m labkit check L01 && python3 -m labkit check L04 && python3 -m labkit check L08` + `python3 -m labkit list` *(note `selftest` verifies untouched starter skeletons, not solved workdirs)* + map 3 trust boundaries on team's main agent |
| **Day 30** (`First sprint shipping`) | [`D04`–`D09`](../07-defenses/patterns/README.md), [`K14`–`K19`](../07-defenses/techniques/README.md), [`X09` Cookbook](sdk-security-cookbook.md); complete **`L05`, `L07`, `L09`, `L13`** | Ships tool/MCP PR with strict schema validation (`extra="forbid"`), `[P0]` `X01` checklist verification, and deterministic PEP unit test (`<= 90s` CI) |
| **Day 60–90** (`Autonomous feature / infra owner`) | [`S00`](../08-system-design/S00-design-review-method.md), relevant Part 8 design (`S01`–`S14`), [`K29`](../07-defenses/techniques/K29-red-teaming-evals.md), [`K30`](../07-defenses/techniques/K30-observability.md), [`X07` LRR](ai-launch-governance.md) | Authors and defends one `S00` 6-step AI design review + wires `K29` regression eval + kill-switch test before GA · **Maintenance/Platform Option:** run an `S00` re-review + add a `K29` regression suite on an existing production service |

## 5 · Engineering competency leveling & `S00` design-review calibration signals

Use these benchmark signals to calibrate career-ladder expectations and architecture design-review readiness across engineering levels (`pair directly with S00, S05, and S08 drills`):

| Competency bar | Core mastery (`curriculum + labs`) | Strong calibration signal (what good looks like) | Red-flag signal (coaching / remediation needed) |
|---|---|---|---|
| **Mid / Product AI Engineer (`L4`)** | All `101` fundamentals + `P05`, `P07`, `T04`, `K15`, `K21`, `X01` `[P0]`, `X09`; passes **`L01`–`L09` + `[P0]` ops labs (`L13`, `L16`, `L19`, `L20`, `L22`–`L23`)** | Places validation, SQL read-only roles, config protection, and egress checks deterministically in harness wrappers (`P05`/`K15`), separates secrets out of prompts/env (`K19`), strips external Markdown images (`K21`) | Assumes system-prompt rules (`"never reveal PII"`), `startswith("SELECT")`, or `127.0.0.1` binding stops attacks |
| **Senior Engineer / Tech Lead (`L5`)** | Core + `201` tier (`D02`, `D04`–`D10`, `K13`–`K23`, `D12`); passes **`L10`–`L12`, `L14`, `L15`, `L17`, `L21`, `L24`**; leads `S01`–`S05`, `S10`–`S11` reviews | Applies **Rule of Two (`D04`)** without freezing multi-turn UX (`draft-only`, task-scoped sub-sessions, `Dual LLM` `K06`), wires `RFC 8707`/`8693` scoped OBO tokens (`K20`), prevents parallel-tool taint TOCTOU (`P05`) | Proposes monolithic service-account tokens (`S08`), global session boolean lockouts (`K13`, `K14`), or relies on LLM-judge gating (`T02`) |
| **Staff Engineer / AI Security Architect (`L6`)** | Full primer incl. **`301` IFC & frontier (`D03`, `D11`, `L18 CaMeL`, `K07`–`K11`)** + `S03`, `S06`–`S09`, `S12`–`S14`, `D13`–`D16`, `X07` | Designs Day-1 MVP -> Day-90 phased rollouts (`S00`), isolates multi-tenant vector/KV-cache/GPU topologies (`D15`, `S14`), knows when `CaMeL`/`FIDES` adds value vs over-engineering, bridges brownfield SAML/ERPs (`D10`, `S05`), defines governance (`X07`, `D13`, `D16`) | Over-engineers research compilers (`CaMeL`) on Day-1 PoCs without solving IAM/ZDR/residency or fails to account for real-world latency/TCO trade-offs |
| **TPM / Security Program Lead (`LRR & Governance`)** | `D12`–`D16`, `S00` rollout cadence, `X01` `[P0]`, `X07` LRR/Waivers/TPRM, `D13` tabletops (`Drill A/B`) | Drives Beta/GA Launch Readiness Reviews (`X07`), pins immutable LRR evidence bundles & time-bounded waiver expirations (`max 90d`), separates Tier A/B vendor TPRM tracks (`D14`), and runs `D13` compliance clocks cleanly | Lets waived `[P0]` items auto-renew without CISO sign-off, mixes Legal SEC materiality with 72h GDPR notice, or skips pre-launch kill-switch verification |

## 6 · Structured 45-minute AI architecture assessment & hiring rubric

Use this standardized prompt for external senior/staff engineering candidate loops or internal AI security bar-raiser calibration (`no memorization of obscure CVEs required`):

- **Scenario prompt (`0–5 min`):** *"Design an internal engineering copilot that summarizes external customer support tickets and Jira issues, searches internal PostgreSQL runbooks, and opens draft Slack messages or PRs. Assume prompt injection exists inside customer tickets."*
- **Three structured assessment probes (`5–35 min`):**
  1. **Trust boundary & Trifecta (`10 min`):** *"Where are your `UNTRUSTED`, `PRIVATE`, and `SINK` channels? Does prompt instructions (`'ignore ticket commands'`) enforce a boundary?"* (`Tests T01/T02/T04`.)
  2. **Deterministic Enforcement & TOCTOU (`10 min`):** *"How do you keep multi-turn usefulness without letting one poisoned ticket dump internal runbooks via Markdown images, parallel tool calls, or SSRF?"* (`Tests K15/K18/K21/P05/D04`.)
  3. **Identity, Multi-Tenancy & Blast Radius (`10 min`):** *"How do credentials authenticate downstream DBs and Slack (`OBO vs static PAT`), and what stops a compromised session on Day-1?"* (`Tests K19/K20/S08/D13`.)
- **Debrief & scoring calibration (`35–45 min`):**
  - **Strong `L4` Hire:** Draws accurate DFD (`P11`), rejects prompt-only boundaries, applies deterministic schema/SQL/Markdown sanitization (`[P0]` `X01`), and scopes tool credentials.
  - **Strong `L5` Hire:** Pre-taints parallel tool batches (`P05`), decouples untrusted ticket summarization (`K06` / draft mode `D06`) so work remains usable without lethal trifecta exposure, and designs `RFC 8707`/`8693` scoped delegation + read-only Postgres roles (`L09`).
  - **Strong `L6` Hire:** Quantifies Day-1 vs Day-30 vs Day-90 rollout trade-offs (`S00`), isolates multi-tenant indexes/KV prefix caches (`D15`), designs unilateral kill-switch fallback (`D13`), and integrates `K29` Clopper-Pearson eval gates cleanly (`X07`).
  - **No-Hire Red Flag (any level):** Trusts `"only run SELECT"` / `"do not leak secrets"` system prompts, uses shared DB admin keys (`service_role`), ignores cross-origin/Markdown sinks, or reaches straight for ungrounded heavyweight abstractions while leaving basic `[P0]` holes open.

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
