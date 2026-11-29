<!-- asp:meta id=D12 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Secure AI development lifecycle

> **ASP-D12** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Bolting a safety prompt on the week before launch guarantees emergency rewrites (`B01`, `B08`, `T02`).** A **Secure AI Development Lifecycle (AI SDLC)** inserts six lightweight checkpoints across shipping: **AI Threat Model (`F05`) -> Secure Design Review (`S00`) -> Pre-Merge Eval Suite (`K29`) -> Targeted Red Team -> Release Gate (Rule-of-Two / Trifecta sign-off) -> Production Monitoring & Feedback Loop (`K30`, `D13`)**. Because model behavior shifts silently whenever prompts, RAG data, MCP servers, or weights change, security regression gates must run continuously in CI — not once per year.

## 🧠 Everyday analogy

You don't build an entire skyscraper, finish the lobby marble, and then call an inspector to ask whether the steel beams can bear wind load. Similarly, once an agent connects directly to customer email, internal CRMs, and outbound web renderers, trying to fix injection purely with a last-minute prompt patch ("please don't leak CRM data") is impossible without redesigning the trust boundaries (`D04`, `S00`).

## The picture

```mermaid
flowchart LR
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    S1["1 · Threat Model (F05)<br/>Map Trifecta + Assets"]:::control --> S2["2 · Design Review (S00)<br/>Rule-of-Two + Isolation"]:::control
    S2 --> S3["3 · CI Evals & Guard Tests (K29)<br/>Deterministic Policy + Harness"]:::control
    S3 --> S4["4 · Red Team & Supply Audit (D14)<br/>MCP Pinning + Safe Weights"]:::control
    S4 --> S5["5 · Release Gate<br/>Pass Baseline ASR / Blast Cap"]:::control
    S5 --> S6["6 · Prod Telemetry & IR (K30 / D13)<br/>Canaries + Kill Switch"]:::trusted
    S6 -.->|"New incidents become regression cases"| S3
```

## How it works

1. **Stage 1 — Data-flow threat modeling (`F05`):** Draw trust boundaries separating `UNTRUSTED` inputs (web, email, PDFs, third-party MCP `tools/list`), `PRIVATE` stores, and external `SINK`s before writing orchestration code. Check the Lethal Trifecta (`T04`).
2. **Stage 2 — Architecture & design review (`S00`):** Apply structural patterns (`D02`–`D11`): eliminate one Trifecta leg, enforce pre-retrieval ACLs (`D08`), isolate sandboxes (`K17`), and move secrets behind brokers (`K19`).
3. **Stage 3 — Continuous security & post-fine-tune safety evals in CI (`K29`, `P03`):** Treat security assertions just like unit tests (`labkit selftest`): assert policy engine rules deny unsafe tool chains deterministically on **every change to prompts, model versions, tool schemas, or guard code**. Crucially, enforce a mandatory **post-fine-tune safety & Instruction Hierarchy re-eval gate (`K29`)** after any custom `SFT`, `LoRA`, or `DPO`/`RL` run before promotion — even benign domain fine-tuning silently erodes safety alignment and instruction precedence (`P03`, `A22`).
4. **Stage 4 — Supply-chain & targeted red-teaming (`D14`, `K29`):** Verify model checksums/formats (`safetensors`, `K25`), pin MCP manifests (`K16`), verify no `0.0.0.0`/unauth dev ports (`L16`), and probe business-logic & multi-turn attacks (`B14`–`B15`).
5. **Stage 5 — Enforceable release gates:** Require explicit architectural sign-off whenever a system intentionally holds all three Trifecta legs (`e.g. mandatory HITL digest checks + egress caps`), backed by tested rollback and emergency kill switches (`D13`).
6. **Stage 6 — Production observability & incident feedback (`K30`, `D13`):** Feed real attempted bypasses and canary alerts straight back into CI security regression suites (`Step 3`) so no fixed class regresses silently on a model upgrade.

### Unified System Inherent Risk-Tiering Matrix (`D12 / X01 / X07 / S00 / D16`)

Align app classification, PR materiality, rollout stage, and `EU AI Act` scrutiny with one shared lookup table:

| System Risk Tier | Scope & examples | Minimum rollout controls (`X01`, `K29`) | Required governance & EU AI Act (`ASP-X07`, `D16`) |
|---|---|---|---|
| **Tier 1 · Low (`Read-Only / Synthetic`)** | Read-only public docs or synthetic Alpha bots (`<= 10` testers, zero prod PII/writes) | Deterministic PR `<90s` gates + all `[P0]` gates (`ACL/RLS qualified to scope`, `S00` Alpha) | Tech Lead + AppSec Alpha LRR (`X07`); EU AI Act Minimal (`Art. 4` literacy) |
| **Tier 2 · Medium (`Scoped Internal Tools`)** | Internal dev/workspace bots (`read-only or draft-only`, single-tenant RAG/SQL views) | All `[P0]` + Beta `[P1]` (`pinning K16`, `D08`), nightly `N >= 20` evals, Gold Dataset shadow check | `EM` + Product Lead + `AppSec` + `Privacy` (if ZDR/DPA) LRR; EU AI Act `Art. 50` notice |
| **Tier 3 · High (`Multi-Tenant / Customer PII / Writes`)** | Enterprise RAG (`S04`), customer support (`S05`), MCP gateway (`S08`), memory (`S10`) | All `[P0]` + `[P1]` + Customer Gold Dataset (`>= 100` queries) + `N >= 100` GA evals (`<= 3%` UB) | Full `S00` + `Tier-3 GA LRR` (`EM, Product VP, CISO/SecArch, Privacy/Legal`); `Art. 50` + GDPR `Art. 35` DPIA |
| **Tier 4 · Critical (`Regulated / Autonomous / Financial`)** | Voice banking (`S12`), checkout (`S13`), Annex III credit/HR scoring, self-hosted prod clusters (`S14`) | All `[P0]` + `[P1]` + `[P2]` (`RFC 8693/DPoP`, Tier-2 WORM vault, `FIDO2` step-up, `K23` breakers) | Same GA approvers + Compliance/SR 11-7/PCI; `EU AI Act Annex III` (`Dec 2027`) / `Annex I` (`Aug 2028`) conformity + `Art. 27` FRIA where triggered |

### Cross-Functional Single-`A` RACI Ownership (`Stages 1–6 & Paved-Road Infra`)

Every governance decision has **exactly one Accountable (`A`) owner**. Product squads must **consume paved-road security primitives**, not re-implement OAuth gateways, egress proxies, or vault sidecars inside every app repo:

| Activity / artifact | Product Eng (`App`) | EM / Tech Lead | Platform / SRE | AppSec / SecOps | Privacy / Legal / TPRM | Product / TPM |
|---|---|---|---|---|---|---|
| **Tier 1–2 `[P0]` hygiene (`K15`, `X01`) & Tier 2 diffs** | **R** (Author & fix) | **A** (Approve PR/Alpha) | C (Shared runtime) | C (`Escalate Tier 3–4`) | I (`D15` checklist) | I |
| **`S00` design review (`Tier 3–4`), `X01` security sign-off & bounded Waivers** | **R** (Author DFD & fixes) | C (Plan remediation) | C (Gateway/infra) | **A** (`CISO/AppSec Sign-off`) | C / **Co-Sign** (ZDR/Reg) | I |
| **Paved-road infra (`S08`, `K17`, `K18`, `K19`, `K20`, Gateway kill switch)** | I / **R** (SDK `X09` + app fallback) | C | **A / R** (Operate platform) | C (Audit policies) | I | I |
| **`AI BOM` (`D14`), `<24h` Fast-Lane mirror SLA & `K29` CI eval policy** | **R** (App evals & triage) | **R** (Flaky-eval triage) | **R** (Mirror SLA & CI) | **A** (Eval & BOM policy) | I | I |
| **Third-party Vendor TPRM (`ASP-X07 §3`, Tier A `<=5d` / Tier B `15–20d`)** | C (Sponsor use case) | I | C (Infra/PSC checks) | **R** (Security/MCP audit) | **A / R** (TPRM, ZDR, IP, DPA) | C |
| **Launch Readiness (`ASP-X07` LRR) coordination & rollout gate** | **R** (Supply evidence) | **R** (Beta/GA sign-off) | C | C (`Holds Sec Gate above`) | C | **A / R** (Drive LRR & Go/No-Go) |
| **Technical IR, kill switch flip (`<= 15m` MTTR) & Tier-2 vault (`D13`)** | C (App fallback) | C | **R** (Gateway toggle) | **A / R** (`SecOps Lead + SRE`) | I | C |
| **Statutory & customer breach notices (`24h` DORA/NIS2/`SEV-1`, `72h` GDPR, `4d` SEC, `Art. 73`)** | I | I | C (Logs/trace export) | C (Forensic facts) | **A / R** (File & notify) | C (Customer comms) |

*(Legend: **R** = Responsible execution, **A** = Single Accountable Final Decision Owner, **C** = Consulted, **I** = Informed.)*

### Change Materiality, PR Triggers & Staging-to-Prod Promotion

| Change tier | Trigger examples (`what changed`) | Required gate & CI budget (`K29`, `D12`) |
|---|---|---|
| **Tier 1 · Self-Serve** | UI wording, minor formatting, prompt copy refinement (`same tools, data, & model`) | **Automated PR CI only (`< 90s`):** deterministic policy tests (`labkit`-style assertions), secret/Unicode lint (`K22`) |
| **Tier 2 · Tech-Lead + Staging Gate** | `AGENTS.md`/`CLAUDE.md` prose edits, model snapshot upgrade, post-`SFT`/`LoRA` weights, **blue/green embedding cutover (`S04`, `D15`)**, new same-tier read-only `RAG` source | `< 90s` PR gate + **Tech-Lead `X01` diff review**; **decouple PR merge from staging-to-prod promotion — promotion stays blocked until async/nightly `K29` (`N >= 20` Beta / `N >= 100` GA) + Gold Dataset passes** (`App + Tech Lead` own flaky-eval triage) |
| **Tier 3 · Full Design Review & LRR** | `.cursor/`, `.claude/`, `**/.mcp.json`, `**/.cursorrules`, `.git/hooks/`, `.github/workflows/`, `**/policy/**`, new Lethal Trifecta leg, new external MCP connector (`S08`), elevated scopes, Tier 3–4 apps, or `ASP-X07` waiver | Mandatory **`S00` 6-step design review**, **`ASP-X07` LRR (`EM, Product VP, CISO/SecArch, Privacy/Legal, Platform` for new `S08` MCPs)**, and `@org/appsec-reviewers` `CODEOWNERS` approval |

```text
# .github/CODEOWNERS — cover all protected dotfiles/workflows without bottlenecking benign prose PRs
AGENTS.md                @org/tech-leads
CLAUDE.md                @org/tech-leads
/.vscode/                @org/appsec-reviewers
/.cursor/                @org/appsec-reviewers
/.claude/                @org/appsec-reviewers
/.agents/                @org/appsec-reviewers
/.git/hooks/             @org/appsec-reviewers
/.github/workflows/      @org/appsec-reviewers @org/platform-infra
**/.mcp.json             @org/appsec-reviewers @org/platform-infra
**/mcp*.json             @org/appsec-reviewers @org/platform-infra
**/.cursorrules          @org/appsec-reviewers
**/policy/**             @org/appsec-reviewers
```

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Microsoft SDL / OWASP SAMM / BSIMM — shifting security left into architecture and CI (`threat model -> SAST/DAST -> release gate -> SOC`).
- **Why it matters for AI & agents:** AI introduces **silent behavioral drift**: swapping `gpt-4o-mini` -> a newer snapshot, installing an extra MCP tool (`A08`), or syncing a public Confluence wiki into RAG (`A12`) quietly breaks security properties overnight without touching application Python code (`S00`).

## Common misconceptions

- **"We red-teamed our chatbot at v1.0 launch, so we're covered."** → False. Every new MCP tool, updated vendor checkpoint, prompt tweak, or RAG index source alters the attack surface and requires incremental eval re-runs (`K29`).
- **"Model-card safety scores guarantee our agent won't leak data."** → False. Vendor model benchmarks measure base conversational helpfulness/harmlessness, **not** your specific enterprise tools, ACL boundaries, or CSP policies (`T02`, `K29`).
- **"AI SDLC means slowing developers down with manual committees for every prompt edit."** → False. Reserve design reviews for *trust-boundary changes* (new data stores, new capabilities, higher scopes) and automate continuous policy/harness checks inside CI (`K29`).

## ✅ Check yourself

<details><summary>Question 1: Which artifact besides source code changes must re-trigger your AI security CI suite (`S00`, `K29`)?</summary>

System prompts, retrieved RAG corpus schemas/ACL configs, connected MCP tool descriptions (`tools/list`), policy rules, and base/fine-tuned model version bumps — because any of them can reopen previously closed attack paths.

</details>

<details><summary>Question 2: Why should Stage 1 & 2 (`F05` + `S00`) precede red-teaming?</summary>

Red-teaming an architecture holding unmitigated Lethal Trifecta access (`untrusted + private + unrestricted sink`) wastes effort confirming the obvious (`T04`). Fix trust boundaries structurally *before* paying humans or harnesses to probe residual edge cases.

</details>

<details><summary>Question 3: How do you close the loop between production IR (`D13`) and development (`D12`)?</summary>

Every real probe, canary trigger, or disclosure (`B01`–`B18`) gets anonymized and added as an automated regression case in the security evaluation harness (`K29`) so future model swaps cannot silently reintroduce it.

</details>

## Further reading

- [S00 · Secure AI system design review method](../../08-system-design/S00-design-review-method.md) · [F05 · Threat modeling](../../01-security-fundamentals/F05-threat-modeling.md)
- [K29 · Red teaming & evaluation harnesses](../techniques/K29-red-teaming-evals.md) · [D16 · Standards & governance map](D16-standards-map.md)
- [X07 · AI launch governance, LRR & waivers](../../09-practice/ai-launch-governance.md) · [X01 · Agent builder checklist](../../09-practice/agent-builder-checklist.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K30 · Agent observability & audit trails](../techniques/K30-observability.md) · [📚 Part 7C](README.md) · [Next: D13 · Detection & incident response for AI systems ➡](D13-detection-and-ir.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
