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

### Cross-Functional RACI Ownership (`Stage 1–6 & Paved-Road Infra`)

Product squads must **consume paved-road security primitives**, not re-implement OAuth gateways, egress proxies, or vault sidecars inside every app repo:

| Activity / artifact | Product Eng (`App`) | Platform / Infra Eng | AppSec / SecOps | Privacy / Legal / GRC | Product / TPM |
|---|---|---|---|---|---|
| **App threat model (`S00`) & `[P0]` tool/schema hygiene (`K15`, `X01`)** | **R** (Author & fix) | C (Shared runtime) | **A / C** (Tier-3 sign-off) | I / C (`D15`) | C |
| **Paved-road infra (`S08` MCP Gateway, `K17` sandboxes, `K18` egress, `K19` broker, `K20` STS)** | I (Integrate SDK `X09`) | **A / R** (Operate platform) | C (Audit policies) | I | I |
| **`AI BOM` (`D14`), CI security evals (`K29`), & post-SFT/LoRA gates** | **R** (App evals) | **R** (Base mirror & CI) | **A** (Gate policy) | I | C |
| **Launch Readiness (`ASP-X07` LRR) & `<= 90d` Waivers** | **R** (Fix plans) | C | **A** (Security sign-off) | **A** (Regulated/ZDR) | **A / R** (Drive LRR) |
| **Telemetry alerts (`K30`), kill switch, & `SEV-1..3` IR (`D13`)** | C (App toggle) | **R** (Gateway toggle) | **A / R** (SOC triage) | C (72h/4d notices) | C (Comms) |

*(Legend: **R** = Responsible, **A** = Accountable / Final Approver, **C** = Consulted, **I** = Informed.)*

### Change Materiality, PR Triggers & CI Budgets

| Change tier | Trigger examples (`what changed`) | Required gate & CI budget (`K29`, `D12`) |
|---|---|---|
| **Tier 1 · Self-Serve** | UI wording, minor formatting, prompt copy refinement (same tools, data, & model) | **Automated CI only (`< 90s` PR gate):** deterministic policy tests (`labkit`-style assertions), secret/Unicode lint (`K22`) |
| **Tier 2 · Tech-Lead + Spot Review** | Model snapshot upgrade, post-`SFT`/`LoRA` weights, new read-only `RAG` source (`same ACL tier`), new scoped tool param | Deterministic PR gate + **Tech-Lead `X01` diff check** + **nightly `N >= 20` live-model `K29` eval** + `AI BOM`/`D15` metadata check |
| **Tier 3 · Full Design Review & LRR** | New Lethal Trifecta leg, new external MCP connector (`S08`), elevated OAuth scopes, high-risk domain (`S04`/`S05`/`S12`/`S13`), or `ASP-X07` waiver | Mandatory **`S00` 6-step design review**, **`ASP-X07` LRR (`+ Privacy/Legal if regulated/ZDR`)**, and AppSec sign-off |

```text
# .github/CODEOWNERS — auto-route high-risk AI trust-boundary diffs without blocking normal app PRs
/.vscode/                @org/appsec-reviewers
/.cursor/                @org/appsec-reviewers
/.claude/                @org/appsec-reviewers
/.agents/                @org/appsec-reviewers
AGENTS.md                @org/appsec-reviewers
CLAUDE.md                @org/appsec-reviewers
**/mcp*.json             @org/appsec-reviewers @org/platform-infra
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
